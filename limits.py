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
    return {"on": True, "rows": out} if out else {}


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


class Limits:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._last: dict = {"on": False, "rows": [], "at": 0}
        self._tried = 0.0

    def get(self, binary: str | None, max_age: float = 60) -> dict:
        """The numbers, asked again when they are older than max_age seconds. When asking fails, the last ones stay,
        with the time they were read."""
        with self._lock:  # two chats finishing together ask once
            if binary and time.time() - self._tried >= max_age:
                raw = ask(binary)
                got = read(raw or {})
                self._tried = time.time()
                if got:
                    self._last = {**got, "at": self._tried}
                else:  # names only: which part of the answer was missing or new
                    names = sorted((raw or {}).get("rate_limits") or {}) if isinstance((raw or {}).get("rate_limits"), dict) else None
                    print(f"[limits] no numbers · answered: {raw is not None} · fields: {names}", flush=True)
            return {**self._last, "tried": self._tried, "now": time.time()}
