#!/bin/bash
# Install the optional SAIA quota footer plugin into OpenCode's config.
# Not called by run.sh or build.sh: nothing happens unless you run this.
set -euo pipefail

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
TARGET="$CONFIG/plugins/quota"
FILES=(index.ts tui.tsx)

# Never follow a symlink into the repo.
remove_target() {
    if [ -L "$TARGET" ]; then
        rm -f "$TARGET"
    else
        rm -rf "$TARGET"
    fi
}

case "${1:-}" in
    --uninstall)
        if [ -e "$TARGET" ] || [ -L "$TARGET" ]; then
            remove_target
            echo "removed $TARGET"
        else
            echo "not installed: $TARGET" >&2
        fi
        exit 0
        ;;
    --link)
        mkdir -p "$CONFIG/plugins"
        remove_target
        ln -s "$SCRIPT_DIR" "$TARGET"
        echo "linked $TARGET -> $SCRIPT_DIR"
        ;;
    "")
        mkdir -p "$TARGET"
        for f in "${FILES[@]}"; do
            install -m 644 "$SCRIPT_DIR/$f" "$TARGET/$f"
        done
        echo "installed $TARGET"
        ;;
    *)
        echo "usage: $0 [--link|--uninstall]" >&2
        exit 1
        ;;
esac

echo
echo "Restart opencode to pick it up. The bar shows up after the first request,"
echo "using the rate-limit headers SAIA returns on that request."
