"""Folders this Tether stays out of: they aren't offered on the start screen or in search, and no chat starts in them.

off-limits.json in the app's data says which: {"owners": [...], "folders": [...]}. An owner is a GitHub account or
organization; any repo with a remote there is off limits, wherever it is. A folder covers everything inside it.
No file: nothing is off limits. This keeps chats from starting there; it doesn't lock the files."""
from __future__ import annotations

import who  # first: clears work keys, sets the personal folder
import json
import re
from pathlib import Path

FILE = who.SUPPORT / "off-limits.json"


def _rules() -> tuple[set[str], list[str]] | None:
    """(owners, folders), or None when the file is there but can't be read."""
    try:
        d = json.loads(FILE.read_text())
        owners, folders = d.get("owners", []), d.get("folders", [])
        if not (isinstance(owners, list) and isinstance(folders, list) and all(isinstance(x, str) and x.strip() for x in owners + folders)):
            return None
        return {o.strip().casefold() for o in owners}, [_real(f) for f in folders]
    except FileNotFoundError:
        return set(), []
    except (OSError, ValueError, AttributeError, TypeError):
        return None


def _real(p: str | Path) -> str:
    return str(Path(p).expanduser().resolve()).casefold()  # the Mac's disk ignores upper and lower case


def _owners(folder: Path) -> set[str]:
    """Who owns the remotes of the repo whose top is this folder, read from git's own config file."""
    g = folder / ".git"
    try:
        if g.is_file():  # a worktree or submodule: .git says where the real one is
            g = (folder / g.read_text().split("gitdir:", 1)[1].strip()).resolve()
            common = g / "commondir"
            if common.exists():
                g = (g / common.read_text().strip()).resolve()
        text = (g / "config").read_text(errors="replace")
    except (OSError, IndexError):
        return set()
    urls = re.findall(r"^\s*(?:push)?url\s*=\s*\"?(.+?)\"?\s*$", text, re.M | re.I)
    return {m.group(1).casefold() for u in urls if (m := re.search(r"[:/]([^/:]+)/[^/]+/?$", u))}


def why(cwd: str | Path) -> str:
    """Why no chat may start in this folder, in a sentence; "" when it may."""
    rules = _rules()
    if rules is None:
        return f"Tether Personal can't read its list of off-limits folders, so it isn't starting chats. Fix or delete {FILE}."
    owners, folders = rules
    if not owners and not folders:
        return ""
    here = Path(cwd).expanduser().resolve()
    tail = "Tether Personal doesn't start chats here. Use your other Tether for it."
    for p in (here, *here.parents):
        if str(p).casefold() in folders:
            return f"{p.name} is on your off-limits list. {tail}"
        hit = _owners(p) & owners if owners and (p / ".git").exists() else None
        if hit:
            return f"{p.name} belongs to {sorted(hit)[0]} on GitHub. {tail}"
    return ""
