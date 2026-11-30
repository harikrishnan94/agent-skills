---
name: clean-change
description: >-
  Run humanize and reduce-complexity over a change of several files, one group
  of related files per subagent, all in parallel. Each read-only subagent
  judges its files against every concern of both skills and reports the exact
  edits; the main agent resolves conflicts and applies them all once. Use when
  asked to run both skills on a PR, a branch or a diff ("run reduce-complexity
  and humanize on PR N", "clean up this branch before review", "simplify and
  humanize this PR", "file by file"), or either skill on a change that spans
  more than one group of files. Fixes by default; asked a question or told
  "report only", it reports without editing. Not for writing new code or for
  bug-hunting.
---

# Clean change: both skills, one group of files per subagent

An agent-written change should need no cleanup round from its reviewer.
`humanize` says what a reader should find in comments, names, tests and
prose; `reduce-complexity` says what the design and the code should not
carry. This skill covers a change of many files without losing depth: each
subagent gets a few related files and judges every hunk of them against
every concern of both skills, while the main agent keeps what only the whole
change shows.

Run both skills unless the user names one; then use only that one's
concerns, and everything else stays the same.

## Step 1 — Scope, intent and the whole change (the main agent)

1. Fix the scope as `reduce-complexity` Step 1 says: the base commit, the
   head, and the file list.
2. Read once: the PR title and description, the linked issue, the review
   threads, the commit messages, and the repository's conventions
   (`AGENTS.md`, `CLAUDE.md`, contributing docs).
3. Write the intent record once (`reduce-complexity` Step 2), each
   requirement marked claimed or verified. With only `humanize`, the goal in
   one sentence and the PR text are enough.
4. Ask the questions no single file shows (`reduce-complexity`, *What it
   looks for*): does each part belong in this change, and is there a simpler
   way to the same goal across files (Step 3's sketch, from the base
   commit). Read the branch history (Step 4). Keep notes: they go into the
   briefs and the report.

## Step 2 — Group the files

- Files with the same stem in one directory form one group: `HashJoin.h` and
  `HashJoin.cpp`; `05022_x.sql` and `05022_x.reference`. In other languages,
  a module and the test file beside it.
- A group with fewer than about 30 added lines joins the other small groups
  of its directory, up to about 300 added lines per batch.
- A large file is still one group; do not split a file.
- Generated files, lockfiles and vendored code get no group. Deleted files
  get no group; Step 1 covers them.

## Step 3 — One read-only subagent per group

When the change has two or more groups and the host has subagents, start one
subagent per group, all in one message, and wait for every report. Never
start them in the background and end your turn.

A group subagent is read-only: it reads and reports, and never edits,
stages, commits or pushes in the user's tree. It may build a prototype in a
scratch directory of its own (`reduce-complexity` Step 7). It reads callers,
callees and any other code it needs, starting from its own files.

The brief is all a subagent knows, so give each one in full:

- the base and the head, and how to read its files there (`git show
  <head>:<path>`, `git diff <base> <head> -- <path>`; the working tree when
  the change is uncommitted);
- its files, with the lines each adds and removes;
- the intent record, the notes from Step 1, and the lines of the PR text,
  the issue and the review threads that bear on its files. The brief may say
  where to look; it never gives a verdict on a comment, a name or a line
  ("this one tells history", "cut this"). The subagent judges each one
  itself, from the skills;
- the absolute path of each skill's `SKILL.md` (resolve symlinks), to read
  in full before anything else;
- the task: judge every hunk of its files against every concern of the
  named skills (each skill's *What it looks for*; for `reduce-complexity`,
  Steps 5 to 7 on its files), and skip scope, intent, applying and the
  report, which the main agent does;
- what to return, below.

Each subagent returns:

- every required change as `file:line`, the skill and the concern, the
  evidence, and the exact old and new text; a change outside its own files
  (a call site of a rename, the same fact commented elsewhere) is marked as
  outside;
- for `humanize`, each comment it keeps with its reason in a few words;
- for `reduce-complexity`, its dropped candidates with what killed them;
- anything that bears on the whole change: a part that may not belong, code
  that copies something in another group, a simpler way that spans files.

## Step 4 — Merge, then apply once

When every report is in, check each finding yourself: re-read every cited
`file:line`, and re-run `reduce-complexity`'s four Step 6 tests on its
findings. A report that did not come back: judge that group yourself first.

Then resolve conflicts:

- two edits on the same lines: re-read the lines, keep the edit from the
  group that owns the file, and fold in what the other one wanted;
- an edit on code another finding deletes: drop it;
- a rename in one group and the old name in another group's edit or
  comment: the new name wins;
- the same fact cut in two files: it stays only where the value is
  computed;
- the same finding from two groups: keep one;
- local findings on code an approach finding replaces: fold them into it.

Apply what each skill's own rules allow (`reduce-complexity` Step 8,
`humanize` fix mode), all at once: approach edits and deletions first, then
renames, then comment and test edits. Then verify as both skills say. Asked a
question or told "report only", apply nothing and report the edits instead.

## Step 5 — One report

- The tree state in one line: what was applied, which files changed, and the
  verification result.
- The whole-change findings and questions: a part that may not belong, a
  simpler way across files.
- The `reduce-complexity` findings in its report structure.
- The `humanize` report: what changed and why, comment lines before and
  after, and the reason of each comment kept, in a few words, file by file.
- What was not covered: a group whose report you could not check, a file
  with no group.

## Without subagents

With one group only, or when the host has no subagents, or when this skill
already runs inside one, judge the groups yourself, one after another, with
the same brief. Still apply every edit once, at the end.
