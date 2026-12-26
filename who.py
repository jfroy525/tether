"""Who this copy of Tether is: Tether Personal, a second app that runs beside another Tether on the same Mac and uses
a Claude subscription. It has its own Claude Code folder (sign-in, settings, chats), its own app data and its own log.

Import this before anything that starts Claude: it clears every key, token and gateway address this process was
started with, and points Claude Code (and everything Claude starts) at the personal folder."""
from __future__ import annotations

import os
from pathlib import Path

NAME = "Tether Personal"
BUNDLE = "local.tether.personal"
CLAUDE_DIR = Path.home() / ".claude-personal"
OTHER_CLAUDE = Path.home() / ".claude"  # the other Tether's (and plain `claude`'s) folder: never read from here
SUPPORT = Path.home() / "Library/Application Support" / NAME
LOG = Path.home() / "Library/Logs" / f"{NAME}.log"

for _k in list(os.environ):
    if _k.startswith(("ANTHROPIC_", "CLAUDE_")) or _k in ("CLAUDECODE", "AWS_BEARER_TOKEN_BEDROCK"):
        del os.environ[_k]
os.environ["CLAUDE_CONFIG_DIR"] = str(CLAUDE_DIR)


def flags(cwd: str | Path) -> list[str]:
    """Claude Code also reads .claude/settings.json in the folder a chat starts in. Started from the home folder,
    that file is the other account's own settings, with its gateway and key: read only this account's there."""
    try:
        shared = (Path(cwd).expanduser() / ".claude").resolve() == OTHER_CLAUDE.resolve()
    except OSError:
        shared = True
    return ["--setting-sources", "user"] if shared else []


# the other account's instructions, which Claude Code would otherwise pick up from a parent folder
SETTINGS = {"claudeMdExcludes": [str(OTHER_CLAUDE / "**")]}


def plain(error: str) -> str:
    """Claude Code says to run /login, which can't open from here: say what does work."""
    if "/login" in error:
        return f"Tether Personal isn't signed in to Claude. In Terminal, run: zsh '{Path(__file__).resolve().parent}/sign-in.sh', then send this again."
    return error
