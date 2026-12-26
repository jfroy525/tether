#!/bin/zsh
# Signs Tether Personal in to your own Claude account. The browser opens; choose the account with your subscription.
# Runs from a folder of its own, because in the home folder Claude Code would also read ~/.claude's settings.
# zsh sign-in.sh --github signs in the GitHub account named in github.json, for this app only.
if [[ "${1:-}" == "--github" || "${1:-}" == "--github-status" ]]; then
  APP="$HOME/Library/Application Support/Tether Personal"
  WANT=$(/usr/bin/plutil -extract user raw -o - "$APP/github.json") || { echo "No GitHub account is set in $APP/github.json"; exit 1; }
  export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
  unset GH_TOKEN GITHUB_TOKEN GH_CONFIG_DIR
  BEFORE=$(gh config get -h github.com user 2>/dev/null)  # this Mac's default account: put back afterwards
  mkdir -p "$APP/gh"
  [[ -f "$APP/gh/config.yml" ]] || printf 'version: "1"\ngit_protocol: https\n' > "$APP/gh/config.yml"  # without it gh converts the folder and can overwrite saved sign-ins
  if [[ "$1" == "--github" ]]; then
    echo "In the browser, sign in as $WANT."
    GH_CONFIG_DIR="$APP/gh" gh auth login --hostname github.com --git-protocol https --web --skip-ssh-key --scopes workflow || exit 1
    [[ -n "$BEFORE" ]] && gh auth switch --hostname github.com --user "$BEFORE" >/dev/null 2>&1
  fi
  GOT=$(GH_CONFIG_DIR="$APP/gh" gh api user --jq .login)
  echo "Tether Personal uses: $GOT"
  echo "The rest of this Mac uses: $(gh api user --jq .login)"
  [[ "$GOT" == "$WANT" ]] || { echo "That isn't $WANT. Run: zsh '${0:A}' --github"; exit 1; }
  exit 0
fi
mkdir -p "$HOME/.claude-personal" && cd "$HOME/.claude-personal"
C=(env -i HOME="$HOME" USER="$USER" TERM="${TERM:-xterm}" LANG="${LANG:-en_US.UTF-8}" PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin" CLAUDE_CONFIG_DIR="$HOME/.claude-personal" claude)
[[ "${1:-}" == "--status" ]] || "${C[@]}" auth login --claudeai
"${C[@]}" auth status --text
