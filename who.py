"""Who this copy of Tether is: Tether Personal, a second app that runs beside another Tether on the same Mac and uses
a Claude subscription. It has its own Claude Code folder (sign-in, settings, chats), its own app data and its own log.

Import this before anything that starts Claude: it clears every key, token and gateway address this process was
started with, and points Claude Code (and everything Claude starts) at the personal folder."""
from __future__ import annotations

import json
import os
from pathlib import Path

NAME = "Tether Personal"
BUNDLE = "local.tether.personal"
CLAUDE_DIR = Path.home() / ".claude-personal"
OTHER_CLAUDE = Path.home() / ".claude"  # the other Tether's (and plain `claude`'s) folder: never read from here
SUPPORT = Path.home() / "Library/Application Support" / NAME
LOG = Path.home() / "Library/Logs" / f"{NAME}.log"
OUTPUTS = Path.home() / "Personal Claude Outputs"  # where files go when this folder exists; ~/Claude Outputs is the other Tether's

for _k in list(os.environ):
    if _k.startswith(("ANTHROPIC_", "CLAUDE_")) or _k in ("CLAUDECODE", "AWS_BEARER_TOKEN_BEDROCK"):
        del os.environ[_k]
os.environ["CLAUDE_CONFIG_DIR"] = str(CLAUDE_DIR)



def _github() -> dict:
    """github.json in this app's data ({"user", "name", "email"}): the GitHub account its chats use. Commits carry that
    name, and gh and git sign in as that account, whatever this Mac's default is. No file: the Mac's own setup applies."""
    try:
        me = json.loads((SUPPORT / "github.json").read_text())
        user, name, email = me["user"], me["name"], me["email"]
        gh = SUPPORT / "gh"  # gh's settings for this app only; the sign-in itself stays in the Mac's keychain
        gh.mkdir(parents=True, exist_ok=True)
        # config.yml marks the folder as current: without it gh "migrates" it and falls back to the Mac's default account
        for f, want in ((gh / "config.yml", 'version: "1"\ngit_protocol: https\n'),
                        (gh / "hosts.yml", f"github.com:\n    git_protocol: https\n    users:\n        {user}:\n    user: {user}\n")):
            if not f.exists() or f.read_text() != want:
                tmp = f.with_name(f"{f.name}.{os.getpid()}")  # swapped in whole: Claude's tools may start at the same moment
                tmp.write_text(want)
                tmp.replace(f)
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    # settings given this way win over the Mac's and over each repo's own
    conf = [("user.name", name), ("user.email", email), ("credential.https://github.com.helper", ""),
            ("credential.https://github.com.username", user),
            ("credential.https://github.com.helper", "!gh auth git-credential")]
    return {"GH_CONFIG_DIR": str(gh), "GIT_CONFIG_COUNT": str(len(conf)),
            **{f"GIT_CONFIG_{w}_{i}": c[j] for i, c in enumerate(conf) for j, w in enumerate(("KEY", "VALUE"))}}


GITHUB = _github()
if GITHUB:
    for _k in ("GH_TOKEN", "GITHUB_TOKEN", "GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
        os.environ.pop(_k, None)
    os.environ.update(GITHUB)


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
