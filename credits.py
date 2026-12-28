"""API credits: pay for a chat with a Claude Console API key instead of the subscription (the Pay with row in the model menu).

The key lives in the Mac's keychain. A chat that pays with credits starts Claude Code with an apiKeyHelper, a command
that reads the key from there, so the key itself is never in a file, a command line or Claude's environment. What was
spent is this app's own estimate, from the cost Claude Code reports; Anthropic's billing page has the exact figure."""
from __future__ import annotations

import who  # first: clears work keys, sets the personal folder
import calendar
import contextlib
import datetime
import fcntl
import json
import os
import re
import subprocess
import threading
import time

SECURITY = "/usr/bin/security"
SERVICE = f"{who.NAME} API credits"
FILE = who.SUPPORT / "credits.json"  # {"days": {"2026-12-28": dollars}, "out": when the credits come back, if they ran out}
KEY = re.compile(r"sk-ant-(?!admin)[A-Za-z0-9_-]{20,300}")
LOW = re.compile(r"credit balance (is )?too low", re.I)
_here = threading.local()
_has: bool | None = None


# ----- the key -----

def _security(*args: str, feed: str | None = None) -> bool:
    try:
        return subprocess.run([SECURITY, *args], input=feed, capture_output=True, text=True, timeout=20).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def _has_item(account: str) -> bool:
    return _security("find-generic-password", "-s", SERVICE, "-a", account)


def _store(account: str, key: str) -> bool:
    """Through stdin, so the key is never on a command line. Read back, since `security -i` hides failures."""
    _security("-i", feed=f'add-generic-password -U -s "{SERVICE}" -a "{account}" -w "{key}"\n')
    try:
        r = subprocess.run([SECURITY, "find-generic-password", "-w", "-s", SERVICE, "-a", account], capture_output=True, text=True, timeout=20)
        return r.stdout.strip() == key
    except (OSError, subprocess.SubprocessError):
        return False


def _drop(account: str) -> None:
    _security("delete-generic-password", "-s", SERVICE, "-a", account)


def has_key() -> bool:
    global _has
    if _has is None:
        _has = _has_item("key")
    return _has


def flags(account: str = "key") -> dict:
    """For Claude Code's --settings: where it gets the key. It comes before the subscription's sign-in there."""
    return {"apiKeyHelper": f"{SECURITY} find-generic-password -w -s '{SERVICE}' -a {account}"}


def check(binary: str | None, account: str = "key") -> dict:
    """One tiny Haiku message (well under a cent), the same way chats are sent: {"ok", "text", "low"}."""
    if not binary:
        return {"ok": False, "text": "Couldn't find the claude command."}
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDECODE"))}, "CLAUDE_CODE_MAX_RETRIES": "1"}
    try:
        p = subprocess.run([binary, "-p", "--model", "haiku", "--system-prompt", "Reply with: ok", "--tools", "", "--no-session-persistence",
                            "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "", "--output-format", "stream-json", "--verbose",
                            "--settings", json.dumps({**flags(account), "disableAllHooks": True})],
                           input="ok", capture_output=True, text=True, timeout=60, env=env, cwd=str(who.SUPPORT))
    except (OSError, subprocess.SubprocessError):
        return {"ok": False, "text": "Claude didn't answer. Try again."}
    source, last = "", {}
    for line in p.stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            source = e.get("apiKeySource") or ""
        elif e.get("type") == "result":
            last = e
    said = str(last.get("result") or "")
    if LOW.search(said):
        return {"ok": True, "low": True, "text": "The key works, but its account has no credits right now."}
    if not last or last.get("is_error"):
        return {"ok": False, "text": "Anthropic didn't accept this key." if last.get("api_error_status") in (401, 403) else (said[:160] or "Claude didn't answer. Try again.")}
    if source != "apiKeyHelper":  # it answered, but on the subscription
        return {"ok": False, "text": "Claude Code didn't use the key. Update it in Settings › Updates and try again."}
    add(float(last.get("total_cost_usd") or 0))
    return {"ok": True, "text": "The key works."}


def save(key: str, binary: str | None) -> dict:
    """Checked first under its own name, so a key that doesn't work never replaces one that does."""
    global _has
    key = str(key or "").strip()
    if not KEY.fullmatch(key):
        return {"ok": False, "text": "That doesn't look like a Claude API key. They start with sk-ant-."}
    try:
        if not _store("checking", key):
            return {"ok": False, "text": "Your Mac's keychain didn't save the key."}
        r = check(binary, "checking")
        if r["ok"]:
            if not _store("key", key):
                return {"ok": False, "text": "Your Mac's keychain didn't save the key."}
            _has = True
            mark_out(None)
        return r
    finally:
        _drop("checking")


def remove() -> None:
    global _has
    _drop("key")
    _has = None
    mark_out(None)


# ----- what was spent -----

def cycle(day: int, now: datetime.date | None = None) -> tuple[datetime.date, datetime.date]:
    """The current billing cycle: its first day and the day the next one starts. Day 31 means the last day of a short month."""
    now, day = now or datetime.date.today(), max(1, min(31, int(day or 1)))
    on = lambda y, m: datetime.date(y, m, min(day, calendar.monthrange(y, m)[1]))
    before = lambda y, m: (y - 1, 12) if m == 1 else (y, m - 1)
    after = lambda y, m: (y + 1, 1) if m == 12 else (y, m + 1)
    here = on(now.year, now.month)
    return (here, on(*after(now.year, now.month))) if now >= here else (on(*before(now.year, now.month)), here)


@contextlib.contextmanager
def _ledger():
    """The file, read and written back under a lock: the recall tool runs in its own process and adds to it too."""
    FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(FILE.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        d = _read()
        was = json.dumps(d, sort_keys=True)
        yield d
        if json.dumps(d, sort_keys=True) != was:
            tmp = FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(d, indent=1))
            tmp.replace(FILE)


def _read() -> dict:
    try:
        d = json.loads(FILE.read_text())
        return {"days": dict(d.get("days") or {}), "out": d.get("out") or 0}
    except (OSError, ValueError, AttributeError, TypeError):
        return {"days": {}, "out": 0}


def add(usd: float) -> None:
    if not usd or usd < 0:
        return
    today = datetime.date.today().isoformat()
    with _ledger() as d:
        d["days"][today] = round(d["days"].get(today, 0) + usd, 6)
        d["out"] = 0  # it paid for something, so there are credits


def mark_out(day: int | None) -> None:
    """The account ran out: until the next cycle, or until something is paid for again. None: it hasn't."""
    with _ledger() as d:
        d["out"] = time.mktime(cycle(day)[1].timetuple()) if day is not None else 0


def state(settings: dict) -> dict:
    """What the window shows: {"key", "spent", "month", "renews" (0 when no day is set), "out"}."""
    day, d = int(settings.get("credits_day") or 0), _read()
    first, nxt = cycle(day)
    spent = sum(v for k, v in d["days"].items() if first.isoformat() <= k < nxt.isoformat())
    return {"key": has_key(), "spent": round(spent, 4), "month": int(settings.get("credits_month") or 0),
            "renews": time.mktime(nxt.timetuple()) if day else 0, "out": bool(d["out"] and d["out"] > time.time())}


# ----- the small Claude calls around a chat (notes, recall) follow what the chat pays with -----

@contextlib.contextmanager
def paying(on: bool):
    was, _here.on = getattr(_here, "on", None), bool(on)
    try:
        yield
    finally:
        _here.on = was


def using() -> bool:
    on = getattr(_here, "on", None)
    return os.environ.get("TETHER_PAY") == "credits" if on is None else on
