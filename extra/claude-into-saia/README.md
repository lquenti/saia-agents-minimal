# Claude into SAIA

Claude Code plans and reviews while cheaper open-weight models on SAIA do the
work, without you passing messages between them. You iterate on Claude's plan
until you say go; then Claude hands each task to `opencode run`, is notified
when the worker exits, reads the Markdown report the worker has to write,
checks the result itself and follows up in the same session until it is done.

## Install

Needs Claude Code and OpenCode on the host (`./setup-host.sh`).

```bash
./install.sh              # link into ~/.claude/skills/claude-into-saia
./install.sh --uninstall
```

Start a new Claude Code session, then just ask, e.g. "plan this and delegate
the pieces to SAIA".

## How a task runs

```bash
delegate.py run [--model gwdg/<model>] <task> <prompt-file|->
delegate.py remove <task>
```

Each task gets a git worktree in `.agent-memory/saia-worktrees/` on branch
`saia/<task>`, and its own OpenCode session; the same task name again is a
follow-up. The model defaults to `MODEL` from `.env`. [`SKILL.md`](SKILL.md)
has the details and the loop Claude follows.

## Host only

Workers run with `--auto`, so they approve their own tool calls, and there is
no container: they can do everything your user can. Each one starts in its
worktree, but nothing keeps it there.

## Files

| File | Role |
| --- | --- |
| `SKILL.md` | tells Claude how to plan, delegate, review and iterate |
| `delegate.py` | runs one task round in its worktree and session |
| `install.sh` | install/uninstall helper |
