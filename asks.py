"""
What happens to a permission request nobody may be there to answer. Bypass chats still get a few: Claude Code asks
before an `rm` it can't pin down, and before any command it can't read well enough to rule one out. In Terminal those
time out after two minutes; Tether's cards used to wait forever, which stopped a chat left working overnight.

unclear() picks out the requests that a plainer command would settle, so they get a no right away with a hint. A
delete Claude Code did understand and calls dangerous is never one of them: that waits for you, then gets a no.
Every request goes in LOG, one JSON line each.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from pathlib import Path

LOG: Path | None = None  # set by workbench.py
LOG_MAX = 1_000_000
WAIT = 120  # seconds; the bypass_wait setting changes it, 0 = wait for the user
TRIES = 3   # after this many unclear commands in one reply, Claude is told to skip the step instead
_lock = threading.Lock()


def unclear(req: dict, cwd: str = "") -> str:
    """"unread" = Claude Code couldn't read the command, "unnamed" = a delete that doesn't say what it removes, "" = neither."""
    why = str(req.get("decision_reason") or "")
    if req.get("tool_name") != "Bash" or req.get("decision_reason_type") != "safetyCheck":
        return ""
    if "be sure it read this command" in why:
        return "unread"
    if re.search(r"\brm\b.*(possibly-empty variable path|statically-unresolvable target)", why):
        return "unnamed"
    m = re.search(r"\brm\b.*?: (.*[*?\[].*)$", why, re.S)
    return "unnamed" if m and _own_folder(m.group(1).strip(), cwd) else ""


def _own_folder(target: str, cwd: str) -> bool:
    """A wildcard inside some folder well below your home or a temp folder. Not one that sweeps your home, the chat's
    own folder or anything above it: nudging Claude to spell those out would be helping it do damage."""
    fixed = os.path.expanduser(re.split(r"[*?\[]", target, maxsplit=1)[0]).rpartition("/")[0]
    if not fixed.startswith("/") or ".." in fixed.split("/"):
        return False
    base = Path(os.path.realpath(fixed))
    here = Path(os.path.realpath(cwd or "/"))
    if base == here or base in here.parents:
        return False
    for root, deep in ((Path(os.path.realpath(Path.home())), 2), (Path("/private/tmp"), 1), (Path("/private/var/folders"), 4)):
        if base == root or root in base.parents:
            return len(base.relative_to(root).parts) >= deep
    return False


def note(kind: str, nth: int = 1) -> str:
    """What Claude is told with the no."""
    if kind == "timeout":
        return ("Nobody answered this permission request in time, so Tether said no. The user may be away: this isn't them "
                "objecting, and it isn't a yes. Don't get the same thing done another way. Carry on with everything that "
                "doesn't need it, and at the end tell the user what you skipped and why.")
    if nth > TRIES:
        return ("Tether said no to this command too, and it did not run. Stop rewriting it: skip this step, carry on with "
                "everything that doesn't need it, and at the end tell the user what you skipped and why.")
    if kind == "unread":
        return ("Tether said no to this command, and it did not run: Claude Code couldn't read it well enough to rule out a "
                "harmful delete. This isn't the user objecting, so keep working. Write it more simply and run it again: plain "
                "bash, no zsh-only syntax such as ${(f)...}, ${(@)...} or ${(P)...}, split into smaller commands if that helps. "
                "If it deletes anything, write out the full path. Don't move it into a script or another tool to avoid the check.")
    return ("Tether said no to this delete, and it did not run: Claude Code couldn't tell what it would remove. This isn't the "
            "user objecting, so keep working. If these are files you made for this task, run it again with the full path of each "
            "thing to delete, with no variables, wildcards or $(...); list them first if you aren't sure. If they aren't yours, "
            "leave them and tell the user at the end. Don't move it into a script or another tool to avoid the check.")


def line(kind: str, nth: int = 1) -> str:
    """The same, for the person reading the chat."""
    what = "a command Claude Code couldn't read" if kind == "unread" else "a delete that didn't say exactly what it removes"
    return f"Tether said no to {what}, and asked Claude to {'skip it' if nth > TRIES else 'rewrite it'}"


def log(sid: str, req: dict, mode: str, model: str, outcome: str) -> None:
    if not LOG:
        return
    inp = req.get("input") or {}
    row = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "chat": sid, "mode": mode, "model": model, "tool": req.get("tool_name", ""),
           "what": str(inp.get("command") or inp.get("file_path") or "")[:2000], "why": str(req.get("decision_reason") or "")[:600],
           "kind": req.get("decision_reason_type") or "", "outcome": outcome, "waited": round(time.time() - req.get("asked_at", time.time()))}
    try:
        with _lock:
            LOG.parent.mkdir(parents=True, exist_ok=True)
            if LOG.exists() and LOG.stat().st_size > LOG_MAX:  # keep the newer half
                rows = LOG.read_text(errors="replace").splitlines(True)
                LOG.write_text("".join(rows[len(rows) // 2:]))
            with open(os.open(LOG, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600), "a") as f:  # commands can hold secrets
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass
