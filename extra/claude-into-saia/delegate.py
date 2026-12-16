#!/usr/bin/env python3
"""Run one task on a SAIA model via `opencode run`, in its own git worktree.

Running the same task again is a follow-up in the same session and worktree.
"""

import argparse
import re
import secrets
import shutil
import subprocess
import sys
from pathlib import Path


REPORT_RULE = """

---
IMPORTANT: Your reply in this chat is not read by anyone. Always answer by
writing Markdown to this file (create or overwrite it, do not commit it):

{report}

Write it as your very last step, also when you are stuck or failed, and put
everything the reviewer needs in it: what you changed, how you checked it, and
what is left open.
"""


def git(*args, capture=False):
    result = subprocess.run(["git", *args], check=True, text=True,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout.strip() if capture else None


def task_name(value):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", value):
        raise argparse.ArgumentTypeError("use lowercase letters, digits, dashes")
    return value


def paths(task):
    """The task's worktree and run folder, anchored on the main worktree."""
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir", capture=True)
    base = Path(common).parent / ".agent-memory" / "saia-worktrees"
    return base, base / task, base / ".runs" / task


def run(args):
    if not shutil.which("opencode"):
        sys.exit("opencode not found (run ./setup-host.sh)")

    prompt = sys.stdin.read() if args.prompt == "-" else Path(args.prompt).read_text()
    if not prompt.strip():
        sys.exit("empty prompt")

    base, worktree, runs = paths(args.task)
    runs.mkdir(parents=True, exist_ok=True)
    # The folder ignores itself, so nothing outside it is touched.
    (base / ".gitignore").write_text("*\n")

    if not worktree.exists():
        # Branches from the caller's HEAD.
        git("worktree", "add", "-q", "-b", f"saia/{args.task}", str(worktree))

    # opencode wants session ids starting with "ses". A fresh one per task, so
    # a task name reused after `remove` does not resume the old conversation.
    session_file = runs / "session"
    if not session_file.exists():
        session_file.write_text(f"ses_saia_{secrets.token_hex(8)}")

    n = len(list(runs.glob("*.prompt.md"))) + 1
    prompt_file, report, trace = (runs / f"{n}{ext}" for ext in (".prompt.md", ".report.md", ".log"))
    # Every round, so the worker can never forget where its answer goes.
    prompt_file.write_text(prompt + REPORT_RULE.format(report=report))

    cmd = ["opencode", "run", "--session", session_file.read_text(),
           "--title", f"saia/{args.task}", "--archived", "--auto"]
    if args.model:
        cmd += ["--model", args.model]

    with prompt_file.open() as stdin, trace.open("w") as log:
        rc = subprocess.run(cmd, cwd=worktree, stdin=stdin, stdout=log,
                            stderr=subprocess.STDOUT).returncode

    print(f"round {n}, exit {rc}\nworktree: {worktree}\ntrace:    {trace}\n---")
    if not report.exists():
        print(f"no report written to {report}, see the trace")
        return rc or 1
    print(report.read_text(), end="")
    return rc


def remove(args):
    _, worktree, runs = paths(args.task)
    git("worktree", "remove", str(worktree))
    git("branch", "-d", f"saia/{args.task}")
    shutil.rmtree(runs, ignore_errors=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True)

    p = sub.add_parser("run", help="start a task, or follow up on one")
    p.add_argument("task", type=task_name, help="e.g. fix-parser")
    p.add_argument("prompt", help="file with the message, or - for stdin")
    p.add_argument("--model", help="override the default, e.g. gwdg/glm-5.3")
    p.set_defaults(func=run)

    p = sub.add_parser("remove", help="delete a task's worktree and merged branch")
    p.add_argument("task", type=task_name)
    p.set_defaults(func=remove)

    args = parser.parse_args()
    try:
        return args.func(args)
    except subprocess.CalledProcessError as e:
        return e.returncode  # git already printed why


if __name__ == "__main__":
    sys.exit(main())
