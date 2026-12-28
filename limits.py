"""Plan limits: how much of the 5-hour and weekly limits of your Claude subscription is used, and when each resets.

Claude Code answers this without a message to Claude, so asking uses none of the limit. The request is marked
experimental there, so anything unexpected in the answer is left out instead of shown."""
from __future__ import annotations

import who  # first: clears work keys, sets the personal folder
import json
import subprocess
import threading
import time
from datetime import datetime, timezone

MAIN = (("five_hour", "5-hour limit"), ("seven_day", "Weekly limit"))
MODELS = (("seven_day_opus", "Opus"), ("seven_day_sonnet", "Sonnet"))  # weekly limits some plans add for one model


def _when(v) -> float | None:
    """A reset time as seconds: the answer may hold an ISO time or a number."""
    if isinstance(v, bool) or v in (None, ""):
        return None
    if isinstance(v, (int, float)):
        return float(v) / (1000 if v > 1e11 else 1)
    try:
        d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
        return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()
    except ValueError:
        return None


def _row(key: str, name: str, w) -> dict | None:
    used = w.get("utilization") if isinstance(w, dict) else None
    if isinstance(used, bool) or not isinstance(used, (int, float)):
        return None
    return {"id": key, "name": name, "used": max(0, min(100, int(used))), "resets": _when(w.get("resets_at"))}


def read(resp: dict) -> dict:
    """{"on": False} without a subscription, {"on": True, "rows": [...]} with one, {} when the numbers didn't come."""
    if resp.get("rate_limits_available") is False:
        return {"on": False, "rows": []}
    got = resp.get("rate_limits")
    if not isinstance(got, dict):
        return {}
    rows = [_row(k, n, got.get(k)) for k, n in MAIN]
    more = [_row(k, f"Weekly limit, {n}", got.get(k)) for k, n in MODELS]
    scoped = got.get("model_scoped")
    for w in scoped if isinstance(scoped, list) else []:
        label = isinstance(w, dict) and (w.get("display_name") or w.get("label") or w.get("name"))
        if isinstance(label, str):
            more.append(_row(f"model:{label}", f"Weekly limit, {label}", w))
    seen, out = set(), []
    for r in rows + more:
        if r and r["name"] not in seen:
            seen.add(r["name"]); out.append(r)
    plan = str(resp.get("subscription_type") or "").replace("claude_", "").replace("_", " ").strip().title()
    return {"on": True, "rows": out, **({"plan": plan} if plan else {})} if out else {}


def ask(binary: str, timeout: float = 20) -> dict | None:
    """Claude Code's own answer, or None. Starts it without connectors or hooks, asks, and stops it."""
    who.SUPPORT.mkdir(parents=True, exist_ok=True)
    try:
        p = subprocess.Popen([binary, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
                              "--no-session-persistence", "--strict-mcp-config", "--setting-sources", "user",
                              "--settings", json.dumps({**who.SETTINGS, "disableAllHooks": True})],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, cwd=str(who.SUPPORT))
    except OSError:
        return None
    timer = threading.Timer(timeout, p.kill)
    timer.start()
    try:
        for rid, req in (("init", {"subtype": "initialize", "hooks": None}), ("use", {"subtype": "get_usage", "skip_behaviors": True})):
            p.stdin.write(json.dumps({"type": "control_request", "request_id": rid, "request": req}) + "\n")
        p.stdin.flush()
        for line in p.stdout:
            e = json.loads(line) if line.startswith("{") else {}
            r = e.get("response") or {}
            if e.get("type") == "control_response" and r.get("request_id") == "use":
                return r.get("response") if r.get("subtype") == "success" and isinstance(r.get("response"), dict) else None
        return None
    except (OSError, ValueError):
        return None
    finally:
        timer.cancel()
        p.kill()
        p.communicate()


def heard(info) -> list[dict]:
    """The limits Claude Code passes on with a reply (rate_limit_event), as rows. Used comes as a share of 1 here."""
    got = info.get("unifiedWindows") if isinstance(info, dict) else None
    rows = []
    for key, name in MAIN:
        w = got.get(key) if isinstance(got, dict) else None
        used = w.get("utilization") if isinstance(w, dict) else None
        if isinstance(used, (int, float)) and not isinstance(used, bool):
            rows.append(_row(key, name, {"utilization": round(used * 100, 4), "resets_at": w.get("resetsAt")}))
    kind, names = info.get("rateLimitType") if isinstance(info, dict) else None, dict(MAIN + tuple((k, f"Weekly limit, {n}") for k, n in MODELS))
    if kind in names and info.get("status") == "rejected":  # this one stopped the message, whatever the share says
        rows = [r for r in rows if r["id"] != kind] + [_row(kind, names[kind], {"utilization": 100, "resets_at": info.get("resetsAt")})]
    return rows


class Limits:
    """The numbers arrive by themselves with replies (heard). Asking is for the rest: at the start, and after use
    elsewhere. Anthropic refuses when asked often, so a refusal means waiting 5 minutes, then longer each time."""
    WAIT, MOST = 300, 3600

    def __init__(self) -> None:
        self._asking = threading.Lock()  # one question at a time; never held while a reply's numbers come in
        self._last: dict = {"on": False, "rows": [], "at": 0}
        self._not_before, self._refused = 0.0, 0

    def heard(self, info) -> dict | None:
        rows = heard(info)
        if not rows:
            return None
        now = {r["id"]: r for r in (*self._last["rows"], *rows)}  # limits a reply doesn't mention stay as they were
        first = [k for k, _ in MAIN if k in now]
        self._last = {**self._last, "on": True, "rows": [now[k] for k in (*first, *(k for k in now if k not in first))], "at": time.time()}
        return self._last

    def get(self, binary: str | None, max_age: float = 60) -> dict:
        """The numbers, asked for when they are older than max_age seconds. When asking fails, the last ones stay,
        with the time they were read."""
        with self._asking:  # two chats finishing together ask once
            now = time.time()
            if binary and now - self._last["at"] >= max_age and now >= self._not_before:
                raw = ask(binary)
                got = read(raw or {})
                if got:
                    self._refused = 0
                    if self._last["at"] <= now:  # else a reply brought newer ones meanwhile
                        self._last = {**got, "at": time.time()}
                else:  # names only: which part of the answer was missing or new
                    wait = min(self.MOST, self.WAIT * 2 ** self._refused)
                    self._refused += 1
                    self._not_before = time.time() + wait
                    names = sorted((raw or {}).get("rate_limits") or {}) if isinstance((raw or {}).get("rate_limits"), dict) else None
                    print(f"[limits] no numbers · answered: {raw is not None} · fields: {names} · next try in {wait // 60} min", flush=True)
            return dict(self._last)
