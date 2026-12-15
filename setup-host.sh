#!/bin/bash
# Set up OpenCode with SAIA on this machine (NO isolation). Then just run `opencode`.
set -eo pipefail
cd "$(dirname "$0")"
. ./.env
CONFIG=~/.config/opencode

read -r -p "Install the newest OpenCode and overwrite $CONFIG/opencode.json? [y/N] " answer
[ "$answer" = y ] || exit 1

# replaces any older version in ~/.opencode/bin
curl -fsSL https://opencode.ai/v2/install | bash

# regenerate the config, but read the key from a file instead of the environment
rm -f .opencode/opencode.json
python3 gen-config.py
mkdir -p "$CONFIG"
sed 's|"settings": {|&"apiKey": "{file:~/.config/opencode/saia-api-key}",|' .opencode/opencode.json > "$CONFIG/opencode.json"
install -m 600 /dev/null "$CONFIG/saia-api-key"
echo "$OPENCODE_API_KEY" > "$CONFIG/saia-api-key"
