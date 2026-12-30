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
# Claude Code 2.1.358's wordings. One that isn't here waits like any other request, so a new wording costs two minutes, not safety.
UNREAD = re.compile(r"be sure it read this command|shell may read (it|this command) differently|too many (nested )?command substitutions"
                    r"|nested commands or function substitutions could not be analyzed|runs rm(,| and) .*could not (be checked|check)", re.S)
UNNAMED = re.compile(r"possibly-empty variable path|statically-unresolvable target|can't tell what (that|it) |follow the directory changes"
                     r"|also changes directories, so this relative glob|known only when it runs|output of a command substitution"
                     r"|expansion whose value this check can't work out")


def unclear(req: dict, cwd: str = "") -> str:
    """"unread" = Claude Code couldn't read the command, "unnamed" = a delete that doesn't say what it removes, "" = neither."""
    why = str(req.get("decision_reason") or "")
    if req.get("tool_name") != "Bash" or req.get("decision_reason_type") != "safetyCheck":
        return ""
    if UNREAD.search(why):
        return "unread"
    if UNNAMED.search(why):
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


def note(kind: str, nth: int = 1, why: str = "") -> str:
    """What Claude is told with the no. It names the part that was asked about, so Claude leaves out that and nothing else."""
    about = f" What it asked about: {why.strip()[:500]}" if why.strip() else ""
    rest = ("Only the part it asked about is off: run everything else in the command without it, and finish the work, checks "
            "included. If the part was emptying a folder, use a new folder instead. At the end, tell the user what you left out.")
    if kind == "timeout":
        return ("Nobody answered this permission request in time, so Tether said no, and the command did not run. The user may be "
                f"away: this isn't them objecting, and it isn't a yes. Don't do that part some other way. {rest}{about}")
    if nth > TRIES:
        return f"Tether said no to this command too, and it did not run. Stop rewriting that part. {rest}{about}"
    if kind == "unread":
        return ("Tether said no to this command, and it did not run: Claude Code couldn't read it well enough to rule out a "
                "harmful delete. This isn't the user objecting, so keep working. Send it again in plain syntax that bash and zsh "
                "both read (no ${(f)...}, ${(@)...} or ${(P)...}), split into smaller commands if that helps. That isn't a "
                "workaround as long as it deletes nothing. If the command deletes anything, by rm or any other means, leave that "
                f"part out and tell the user at the end.{about}")
    return ("Tether said no to this command, and it did not run: Claude Code couldn't tell what its delete would remove. This isn't "
            "the user objecting, so keep working. If you made those files for this task, run it again with the full path of each "
            "thing to delete: no variables, wildcards or $(...), and no cd in the same command. List them first if you aren't "
            "sure. If they aren't yours, leave them, run the rest without the delete, and tell the user at the end. Don't move the "
            f"delete into a script or another tool to avoid the check.{about}")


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
