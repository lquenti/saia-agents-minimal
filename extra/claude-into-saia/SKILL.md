---
name: claude-into-saia
description: Delegate well-scoped coding tasks to cheaper open-weight models on SAIA (GWDG) through OpenCode, each in its own git worktree, then review and iterate on their work. Use when the user asks to delegate, offload or hand work to SAIA, OpenCode or open-weight agents, or when a plan splits into concrete tasks a cheaper model can do.
---

# Delegating to SAIA agents

You plan and review; workers on SAIA do the typing. They start with no
context, so write tasks they cannot misread, and check their work yourself.

```
~/.claude/skills/claude-into-saia/delegate.py run [--model gwdg/<model>] <task> <prompt-file|->
~/.claude/skills/claude-into-saia/delegate.py remove <task>
```

Run it from inside the repo. Each task gets a worktree on branch `saia/<task>`,
branched from your current `HEAD` (uncommitted changes are not in it), and an
OpenCode session. The same task name again is a follow-up in that session and
worktree. Only pass `--model` when the user asks or a task clearly needs it.

Workers answer only through a Markdown report file: the script tells them
where in every prompt, and prints the report when they exit. A round without
a report exits non-zero; treat it as failed and read the trace.

## The plan comes first, and the user says go

**Never run `delegate.py` before the user has explicitly said go.** This is a
hard rule:

1. Split the work into small tasks: one goal, a few files, checkable with one
   command. When unsure, go smaller.
2. Present the plan: each task with its name, goal, the files it touches, its
   "done when" check, and the model if not the default; plus what you keep
   for yourself and in which order things run.
3. Iterate on it with the user for as many rounds as they want. Change what
   they ask for and show the updated plan each time.
4. Only an explicit go starts the work ("go", "do it", "ship it to SAIA").
   Feedback, questions, "looks good", "makes sense" or silence are not a go:
   ask "Should I go?" instead.

The go covers the plan as approved. Follow-up rounds on an approved task need
no new go. A new task, a dropped task or a different approach does: stop,
show the changed plan and wait for go again.

## The loop, after go

1. **Write the task.** One prompt per task, with:
   - *Goal*: one or two sentences.
   - *Context*: files and functions involved, with paths.
   - *Constraints*: what must not change, style, no new dependencies.
   - *Out of scope*: what not to do or explore. Cheaper models take
     absolutes like "exactly" or "all" literally; only use them when meant.
   - *Done when*: a concrete check, ideally a command that must pass.

   Always run `delegate.py` as a background command, so you are notified when
   the worker exits. Independent tasks can run side by side. If one runs
   long, read its trace to see whether it is stuck or wandering.
2. **Verify.** Do not trust the report: read `git status` and `git diff` in
   the worktree and run the "done when" check yourself.
3. **Iterate.** If it falls short, follow up with the same task name, saying
   exactly what is wrong. After three rounds without success, do it yourself
   or tell the user why it fails.
4. **Land it.** Commit in the worktree if the worker did not, merge
   `saia/<task>` into your branch, then `remove <task>`.

Keep the user briefly posted on which tasks went out and how each review
went. They should never have to tell you a worker is done.
