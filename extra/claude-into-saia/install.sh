#!/bin/bash
# Link the optional claude-into-saia skill into Claude Code's skills folder.
# Not called by run.sh or build.sh: nothing happens unless you run this.
set -euo pipefail

TARGET="$HOME/.claude/skills/claude-into-saia"

case "${1:-}" in
    --uninstall) rm -rf "$TARGET"; echo "removed $TARGET" ;;
    "")
        mkdir -p "$(dirname "$TARGET")"
        ln -sfn "$(cd "$(dirname "$0")" && pwd)" "$TARGET"
        echo "linked $TARGET"
        echo "Start a new Claude Code session to pick it up."
        ;;
    *) echo "usage: $0 [--uninstall]" >&2; exit 1 ;;
esac
