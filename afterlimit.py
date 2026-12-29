"""After a plan limit resets: chats the limit stopped partway through carry on by themselves.

Claude Code only does this on its own screen, not when an app runs it (claude -p). One minute after the reset each
stopped chat gets a short message to continue; if the limit still refuses it, once more two minutes later. Kept in a
file, so quitting while it waits is fine. At most three times in a row for a chat, until you send it a message."""
from __future__ import annotations

import who  # first: clears work keys, sets the personal folder
import json
import re
import sys
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import history
import recall

FILE = who.SUPPORT / "after-limit.json"  # {chat: {"state", "at" reset, "due" next try, "try", "runs", "name", "cwd", "title", "why"}}
FIRST, SECOND = 60, 180      # seconds after the reset: the first try, and the second if that was refused
RUNS = 3                     # automatic continues in a row
FAR, OLD = 86400, 12 * 3600  # a reset further away isn't waited for; one missed by this much is dropped
MARK = "[Tether after limit]"
TEXT = (f"{MARK} The usage limit that stopped you has reset. Carry on from where you stopped. Helper agents and background work "
        "may have failed when the limit hit, so check them and restart what's still needed. If everything was already finished, just say so.")
HIT = re.compile(r"hit your ((?:5-hour|session|weekly|opus|sonnet|fable)[a-z0-9 -]{0,24}?limit)|usage limit reached", re.I)
CLOCK = re.compile(r"resets (?:at )?(\d{1,2})(?::(\d\d))?\s*([ap]m)(?: \(([\w/+-]+)\))?", re.I)


def when(text: str, now: float) -> float | None:
    """The reset time from Claude Code's words: "resets 3:20am (America/Denver)". A day in it means it's far off: None."""
    m = CLOCK.search(text or "")
    if not m or not 1 <= int(m[1]) <= 12:
        return None
    try:
        zone = ZoneInfo(m[4]) if m[4] else None
    except (OSError, ValueError, KeyError):
        zone = None
    t = datetime.fromtimestamp(now, zone)
    at = t.replace(hour=int(m[1]) % 12 + (12 if m[3].lower() == "pm" else 0), minute=int(m[2] or 0), second=0, microsecond=0)
    return (at if at > t else at + timedelta(days=1)).timestamp()


def stopped(f: Path) -> dict | None:
    """A saved chat whose last answer was the limit, with nothing from you after it: {"cwd", "text", "ts"}."""
    with open(f, "rb") as h:
        h.seek(max(0, f.stat().st_size - 3_000_000))
        lines = h.read().decode("utf8", "replace").splitlines()
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e, dict) or e.get("isSidechain") or e.get("type") not in ("user", "assistant"):
            continue
        c = (e.get("message") or {}).get("content")
        if e["type"] == "user":
            if e.get("isMeta") or e.get("promptSource") == "system" or (isinstance(c, list) and any(b.get("type") == "tool_result" for b in c if isinstance(b, dict))):
                continue  # a schedule's own prompt, or a tool's answer
            return None
        text = c if isinstance(c, str) else " ".join(b.get("text") or "" for b in c or [] if isinstance(b, dict))
        if not (e.get("isApiErrorMessage") and e.get("error") == "rate_limit" and HIT.search(text)):
            return None
        return {"cwd": e.get("cwd") or "", "text": text, "ts": datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")).timestamp()}
    return None


class After:
    def __init__(self, api) -> None:
        self.api, self._lock, self._up = api, threading.RLock(), 0.0
        try:
            self.d = {k: v for k, v in json.loads(FILE.read_text()).items() if isinstance(v, dict)}
            self._scan = False
        except (OSError, ValueError, AttributeError):
            self.d, self._scan = {}, True  # first start with this: look for chats a limit already stopped
        for e in self.d.values():
            if e.get("state") == "sent":
                e["state"] = "done"

    @property
    def on(self) -> bool:
        return self.api.settings.get("auto_continue", True) is not False

    def waiting(self, sid) -> bool:
        return self.d.get(sid, {}).get("state") in ("wait", "sent")

    def state(self) -> dict:
        with self._lock:
            return {k: {x: e.get(x) for x in ("state", "at", "due", "name", "why")} for k, e in self.d.items() if self.on and e["state"] in ("wait", "stuck")}

    def _changed(self) -> None:
        try:
            FILE.parent.mkdir(parents=True, exist_ok=True)
            tmp = FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.d, indent=1))
            tmp.replace(FILE)
        except OSError as exc:
            print(f"[after limit] couldn't save: {exc}", file=sys.stderr, flush=True)
        self.api._emit({"type": "after_limit", "waits": self.state()})

    # ----- what happens in a chat -----

    def ended(self, sid: str, ev: dict, cwd: str = "", title: str = "", now: float | None = None) -> None:
        """A reply ended. ev["limit"] ({"resets", "text", "moved"}) when the plan's limit stopped it."""
        now, hit = now or time.time(), ev.get("limit")
        with self._lock:
            e = self.d.get(sid)
            if not hit:
                if e and (e["state"] == "sent" or (ev.get("ok") and e["state"] in ("wait", "stuck", "off"))):  # it got through
                    e["state"] = "done"
                    self._changed()
                return
            if not self.on:
                return
            e = e or {"state": "done", "try": 0, "runs": 0}
            at = hit.get("resets") if (hit.get("resets") or 0) > now else when(hit.get("text") or "", now)
            same = bool(at and abs(at - e.get("at", 0)) < 120)
            if e["state"] in ("wait", "off") and (same or not at):
                return  # a schedule or a queued job ran into the same limit again
            refused = e["state"] == "sent" and not hit.get("moved")
            if refused and e["try"] == 1:
                e.update(state="wait", due=max(e["at"] + SECOND, now + 5))
            elif not at or at - now > FAR:
                e.update(state="stuck" if refused else "done", why="refused")
            elif e["runs"] >= RUNS:
                e.update(state="stuck", why="often")
            else:
                n = HIT.search(hit.get("text") or "")
                e.update(state="wait", at=at, due=at + FIRST, name=(n and n[1]) or "usage limit", why="", **{"try": 0})
            e.update(cwd=cwd or e.get("cwd", ""), title=title or e.get("title", ""))
            self.d[sid] = e
            print(f"[after limit] {sid[:8]} {e['state']} {time.strftime('%H:%M:%S', time.localtime(e.get('due') or now))}", file=sys.stderr, flush=True)
            self._changed()

    def spoke(self, sid: str) -> None:
        """You sent a message, or the chat pays with credits now: nothing to wait for, and the count starts over."""
        with self._lock:
            if self.d.pop(sid, None):
                self._changed()

    def cancel(self, sid: str) -> None:
        with self._lock:
            if sid in self.d:
                self.d[sid]["state"] = "off"  # for this reset; the next limit starts fresh
                self._changed()

    def again(self, sid: str) -> None:
        with self._lock:
            if sid in self.d:
                now = time.time()
                self.d[sid].update(state="wait", at=now - FIRST, due=now, runs=0, **{"try": 0})
                self._changed()

    # ----- the clock -----

    def look(self, now: float | None = None) -> None:
        now = now or time.time()
        for f in history.PROJECTS.glob("*/*.jsonl") if history.PROJECTS.exists() else []:
            try:
                if now - f.stat().st_mtime > OLD or f.stem in self.d or f.stem in self.api._meta()["pay"] or recall.moved_on(f.stem):
                    continue
                s = stopped(f)
                at = s and when(s["text"], s["ts"])
                if at and at - now < FAR and now - at < OLD:
                    n = HIT.search(s["text"])
                    self.d[f.stem] = {"state": "wait", "at": at, "due": at + FIRST, "try": 0, "runs": 0, "name": (n and n[1]) or "usage limit", "why": "", "cwd": s["cwd"], "title": ""}
            except (OSError, ValueError, KeyError, TypeError):
                continue

    def tick(self, now: float | None = None) -> None:
        now = now or time.time()
        if not self.api._ready:
            return
        self._up = self._up or now
        if self._scan:
            self._scan = False
            with self._lock:
                if self.on:
                    self.look(now)
                self._changed()
        if now - self._up < 10:  # the window is still opening its chats
            return
        with self._lock:
            gone = [k for k, e in self.d.items() if e["state"] == "wait" and (not self.on or now - e["due"] > OLD or k in self.api._handed or recall.moved_on(k) or not history.find_file(k))]
            for k in gone:
                del self.d[k]
            due = [k for k, e in self.d.items() if e["state"] == "wait" and now >= e["due"]]
            for k in due:
                e = self.d[k]
                e.update(state="sent", runs=e["runs"] + (e["try"] == 0), **{"try": e["try"] + 1})
            if gone or due:
                self._changed()
        for k in due:
            self._go(k)

    def _go(self, sid: str) -> None:
        e = self.d.get(sid) or {}
        s = self.api._sessions.get(sid)
        if s and s.status in ("running", "waiting", "starting"):  # already going, from its own schedule: how that ends decides
            return
        line, first = f"Continued after the {e.get('name') or 'usage limit'} reset", e.get("try") == 1
        try:
            if first:
                self.api._switch_line(sid, line)
            if not s:
                self.api.open_session(sid, e.get("cwd") or str(Path.home()), e.get("title") or "")
            self.api._emit({"type": "continuing", "sid": sid, "cwd": e.get("cwd") or "", "title": e.get("title") or "", "line": line if first else ""})
            if not s:
                time.sleep(2)  # the window opens it first, so it shows the reply from the start
            r = self.api._say(sid, TEXT)
        except Exception as exc:  # noqa: BLE001 - one chat's trouble mustn't stop the others
            r = {"error": str(exc)}
        print(f"[after limit] {sid[:8]} continued, try {e.get('try')}: {r}", file=sys.stderr, flush=True)
        if r.get("error"):
            with self._lock:
                if sid in self.d:
                    self.d[sid].update(state="stuck", why="error")
                    self._changed()

    def run(self) -> None:
        while True:
            try:
                self.tick()
            except Exception as exc:  # noqa: BLE001
                print(f"[after limit] {exc!r}", file=sys.stderr, flush=True)
            time.sleep(3)
