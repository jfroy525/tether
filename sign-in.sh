#!/bin/zsh
# Signs Tether Personal in to your own Claude account. The browser opens; choose the account with your subscription.
# Runs from a folder of its own, because in the home folder Claude Code would also read ~/.claude's settings.
mkdir -p "$HOME/.claude-personal" && cd "$HOME/.claude-personal"
C=(env -i HOME="$HOME" USER="$USER" TERM="${TERM:-xterm}" LANG="${LANG:-en_US.UTF-8}" PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin" CLAUDE_CONFIG_DIR="$HOME/.claude-personal" claude)
[[ "${1:-}" == "--status" ]] || "${C[@]}" auth login --claudeai
"${C[@]}" auth status --text
