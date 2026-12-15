# Quota footer

Shows your SAIA request quota in the OpenCode prompt footer:

```
1h 238/40,000 0.6% (1h16m) | 1d 300/80,000 0.4% (7h16m)
```

`x/y` is requests used of the hourly and daily allowance, followed by the reset
countdown. It goes yellow at 50% and red at 80%.

It hooks the `x-ratelimit-*` headers SAIA already returns on every request, via
`ctx.session.hook("http.response")`, so it adds no traffic of its own. The server
half writes `.local/state/opencode/saia-quota.json`; the TUI half reads it. Since
the counters are per API key and cover all models, the bar moves only when a
request happens — just the countdown ticks while idle.

## Install

```bash
./install.sh            # copy into ~/.config/opencode/plugins/quota
./install.sh --link     # symlink instead, so repo edits apply live
./install.sh --uninstall
```

Restart `opencode` afterwards. The bar appears once the first request has come
back.

In the container only `opencode.json` is mounted, so a host install does nothing
there. Mount it in the `docker run` of `./run.sh`, or bake it into the
Dockerfile like any other tool:

```bash
-v "$SCRIPT_DIR/extra/quota:/home/agent/.config/opencode/plugins/quota:ro"
```

## Files

| File | Role |
| --- | --- |
| `index.ts` | server half, captures the headers |
| `tui.tsx` | TUI half, draws the footer |
| `install.sh` | install/uninstall helper |
