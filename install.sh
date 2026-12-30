#!/usr/bin/env bash
# Installs (or removes) the likeapro skill for Claude Code.
# Usage: bash install.sh [--uninstall]
set -euo pipefail

src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills/likeapro"
skills_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
dest="$skills_dir/likeapro"

# An existing version is set aside, never erased. The backup goes outside
# skills/, otherwise Claude Code would load it as a second skill.
backup() {
  local dir
  mkdir -p "$(dirname "$skills_dir")/backups"
  dir="$(mktemp -d "$(dirname "$skills_dir")/backups/likeapro-XXXXXX")"
  mv "$dest" "$dir/"
  echo "Previous version kept in $dir"
}

case "${1:-}" in
  "")
    if [ -e "$dest" ]; then
      if diff -rq "$src" "$dest" >/dev/null; then
        echo "likeapro is already up to date."
        exit 0
      fi
      backup
    fi
    mkdir -p "$skills_dir"
    cp -R "$src" "$dest"
    echo "likeapro is installed. Open a new session and type /likeapro."
    ;;
  --uninstall)
    if [ -e "$dest" ]; then
      backup
      echo "likeapro is removed."
    else
      echo "likeapro is not installed."
    fi
    ;;
  *)
    echo "Usage: bash install.sh [--uninstall]" >&2
    exit 2
    ;;
esac
