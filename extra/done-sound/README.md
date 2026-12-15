# Done sound

Turns on the sound OpenCode already plays when a session finishes.

This is a config toggle, not a plugin. It only edits
`~/.config/opencode/cli.json` (or `$XDG_CONFIG_HOME/opencode/cli.json`);
OpenCode does the rest.

## Install

```bash
./install.sh                    # built-in sound, volume 1.0
./install.sh --sound ~/done.mp3 # use your own file
./install.sh --volume 0.6       # change the volume
./install.sh --disable          # turn it off
```

`--sound` copies the file to `~/.config/opencode/sounds/done.<ext>` and
points `attention.sounds.done` at it. `--volume` takes `0` to `1`.
`--disable` sets `attention.sound` to `false` and removes a sound file
installed by this script; it does not restore an earlier configuration.

It writes only the keys it needs, keeps the rest of the file, and the change
applies live without restarting OpenCode.

## Host only

No Docker support: `run.sh` mounts only `opencode.json`, and the container has
no audio device. If you want container support, a PR is welcome.

## Files

| File | Role |
| --- | --- |
| `install.sh` | thin wrapper |
| `install.py` | merges the settings into `cli.json` |
