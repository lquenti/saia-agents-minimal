#!/usr/bin/env python3
"""Enable OpenCode's built-in "session done" sound.

OpenCode already plays this sound; the script only turns it on in
~/.config/opencode/cli.json and optionally points the "done" slot at a file.
"""

import argparse
import json
import os
import sys
from pathlib import Path

SCHEMA = "https://opencode.ai/v2/cli.json"
DEFAULT_VOLUME = 1.0


def config_dir():
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "opencode"


def load(path):
    if not path.exists():
        return {"$schema": SCHEMA}
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        sys.exit(f"{path}: not valid JSON ({exc})")
    if not isinstance(data, dict):
        sys.exit(f"{path}: expected a JSON object")
    return data


def section(parent, key):
    value = parent.get(key)
    if value is None:
        value = {}
        parent[key] = value
    if not isinstance(value, dict):
        sys.exit(f'cli.json: "{key}" must be an object')
    return value


def save(path, data):
    path = path.resolve() if path.is_symlink() else path
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(f"{path}.tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n")
    tmp.replace(path)


def enable(data, sound, volume):
    attention = section(data, "attention")
    attention["sound"] = True
    if volume is not None:
        attention["volume"] = volume
    elif "volume" not in attention:
        attention["volume"] = DEFAULT_VOLUME

    if sound is None:
        return "enabled the built-in done sound"

    dest = config_dir() / "sounds" / f"done{sound.suffix}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(sound.read_bytes())
    section(attention, "sounds")["done"] = str(dest)
    return f"enabled {sound} (copied to {dest})"


def disable(data):
    attention = data.get("attention")
    if not isinstance(attention, dict):
        return "nothing to disable"

    changed = attention.get("sound") is not False
    attention["sound"] = False

    sounds = attention.get("sounds")
    done = sounds.get("done") if isinstance(sounds, dict) else None
    if isinstance(done, str):
        path = Path(done)
        if path.parent == config_dir() / "sounds" and path.stem == "done":
            del sounds["done"]
            path.unlink(missing_ok=True)
            changed = True
            if not sounds:
                del attention["sounds"]

    if not changed:
        return "already disabled"
    return "turned attention sounds off"


def main():
    parser = argparse.ArgumentParser(
        prog="install.sh",
        description="Enable the built-in sound OpenCode plays when a session finishes.",
    )
    parser.add_argument("--sound", type=Path, metavar="FILE", help="use this sound file")
    parser.add_argument("--volume", type=float, metavar="0-1", help="set the volume")
    parser.add_argument("--disable", action="store_true", help="turn the sound off")
    args = parser.parse_args()

    if args.disable and (args.sound or args.volume is not None):
        parser.error("--disable cannot be combined with --sound or --volume")
    if args.volume is not None and not 0 <= args.volume <= 1:
        parser.error("--volume must be between 0 and 1")
    if args.sound and not args.sound.is_file():
        parser.error(f"{args.sound}: no such file")

    path = config_dir() / "cli.json"
    if args.disable and not path.exists():
        print(f"not installed: {path}")
        return

    data = load(path)
    message = disable(data) if args.disable else enable(data, args.sound, args.volume)
    if message in ("nothing to disable", "already disabled"):
        print(message)
        return

    save(path, data)
    print(message)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
