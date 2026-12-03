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

**Never self-review in the authoring context.** This skill must run from a
context that did not write or edit the change — spawning fresh read-only
group subagents from the top-level orchestrator, or one fresh read-only
reviewer subagent when there is a single group. If this skill is invoked
inside an authoring worker or delegated run that just wrote the code and
cannot spawn fresh subagents, stop and hand back to the parent (`clean-change
not run: authoring context cannot spawn a fresh reviewer`) instead of judging
your own code inline.

## Step 1 — Scope, intent and the whole-PR map (the main agent)

1. Fix the scope as `reduce-complexity` Step 1 says: the base commit, the
   head, and the file list (`git diff --name-status <base> <head>` and
   `--numstat`).
2. Read once: the PR title and description, the linked issue, the review
   threads, the commit messages, and the repository's conventions
   (`AGENTS.md`, `CLAUDE.md`, contributing docs).
3. Write the two-bucket intent record once (`reduce-complexity` Step 2):
   - **Intent and spirit (fixed):** workload or bug, observable SQL/API
     behavior, settings, wire/on-disk format, safety invariants and
     performance floors, each requirement marked claimed or verified.
   - **Prescribed mechanisms (challengeable):** named helpers, flags, file
     splits, class or struct layouts, reviewer-suggested shapes, and paths
     asked for or ruled out earlier — each marked to falsify against `<head>`.
   With only `humanize`, the goal in one sentence, the PR text and the repo's
   test conventions are enough.
4. Build the **whole-PR structural map**:
   - every **single-importer new file or header** (`diff-filter=A`, with its
     sole importer), so its group looks to fold and delete the file;
   - every **`<base>` file with a small diff** (a few added fields, flags or
     hooks), so its group looks to move that state into the new path and
     return the `<base>` file to zero diff;
   - the whole-change questions (`reduce-complexity`, *What it looks for*):
     whether each part belongs, Step 3's sketch from `<base>`, and Step 4's
     branch history.

## Step 2 — Group the files

- **All PR-added and PR-edited tests form one test group** across unit tests
  (`gtest`, `pytest`, `unittest`) and functional or end-to-end tests (`.sql`
  with their `.reference` files), instead of splitting tests into 300-line
  batches or attaching them to production stems where cross-file overlap is
  invisible. Read large `.reference` bodies selectively. When PR-added test
  logic exceeds roughly 1,500 lines (excluding `.reference` files), run one
  dedicated cross-test overlap subagent across all test files alongside
  per-batch `humanize` subagents.
- Production files with the same stem in one directory form one group:
  `HashJoin.h` and `HashJoin.cpp`. Attach each single-importer new file or
  header from Step 1's map to its sole caller's group so one subagent owns
  folding it.
- A production group with fewer than about 30 added lines joins the other
  small production groups of its directory, up to about 300 added lines per
  batch.
- A large file is still one group; do not split a file.
- Generated files, lockfiles and vendored code get no group. Deleted files
  get no group; Step 1 covers them.

## Step 3 — One read-only subagent per group

When the change has two or more groups and the host has subagents, start one
subagent per group, all in one message, and wait for every report. With a
single group inside an authoring session, start one fresh read-only subagent
for it. Never start them in the background and end your turn, and never pass
the authoring conversation into a subagent's brief.

A group subagent is read-only: it reads and reports, and never edits,
stages, commits or pushes in the user's tree. It may build a prototype in a
scratch directory of its own (`reduce-complexity` Step 7). It reads callers,
callees, tests and any other code it needs, starting from its own files.

The brief is all a subagent knows, so give each one in full:

- the base and the head, and how to read its files there (`git show
  <head>:<path>`, `git diff <base> <head> -- <path>`; the working tree when
  the change is uncommitted);
- its files, with the lines each adds and removes;
- the **Intent (fixed) vs. Prescribed Mechanisms (challengeable)** split, the
  **whole-PR structural map** (calling out every single-importer new header
  and small-diff `<base>` file in or bordering its group so the subagent
  tries to eliminate those diffs completely), the Step 1 notes, the repo
  conventions (`AGENTS.md`), and the lines of the PR text, issue and review
  threads that bear on its files. The brief states facts and where to look;
  it never pre-judges a comment or a guard ("this one tells history", "cut
  this");
- the absolute path of each skill's `SKILL.md` (resolve symlinks), to read
  in full before anything else;
- the task: judge every hunk of its files against every concern of the
  named skills (each skill's *What it looks for*; for `reduce-complexity`,
  Steps 5 to 7 on its files, including trying to falsify every prescribed
  mechanism touching its files; for the test group, pruning superseded
  construction-wave unit tests, trimming cross-product matrices, and merging
  duplicate-setup new test files alongside comment and label checks), and
  skip scope, intent, applying and the report, which the main agent does;
- what to return, below.

Each subagent returns:

- every required change as `file:line`, the skill and the concern, the
  evidence, and the exact old and new text; a change outside its own files
  (a call site of a rename, a `<base>` interface field no longer needed, the
  same fact commented elsewhere) is marked as outside;
- for `humanize`, each comment it keeps with its reason in a few words, and
  each pruned, merged or trimmed PR test with the kept test covering its
  path;
- for `reduce-complexity`, its falsification checks on prescribed mechanisms
  and its dropped candidates with what killed them;
- anything that bears on the whole change or unlocks cuts in other groups: a
  part that may not belong, code that copies another group, a simpler way
  across files, or symbols in other groups that become dead if a caller here
  is simplified.

## Step 4 — Merge, apply, and sweep second-order orphans

When every report is in, check each finding yourself: re-read every cited
`file:line`, and re-run `reduce-complexity`'s four Step 6 tests on its
findings. If a subagent failed to return, start one fresh replacement
subagent for that group (or judge it yourself only if this context did not
write the code).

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

Asked a question or told "report only", apply nothing and report the edits
instead.

Otherwise apply what each skill's own rules allow (`reduce-complexity` Step 8,
`humanize` fix mode): internal approach edits, multi-file restructures, file
folds and deletions first, then test merges and trims, then renames, then
comment and prose edits.

**Second-order orphan sweep.** Deleting a construct in one group often frees
parameters, fields, single-caller headers or `<base>` interface additions in
other groups that still had a caller when the parallel subagents read `<head>`.
Before final verification, grep every symbol, field, parameter and `#include`
or import touched or removed by Step 4's structural cuts across the PR diff.
Strip newly orphaned in-diff parameters, fields, single-caller headers and
`<base>` residue — repeating once if that sweep deletes another symbol — then
run full verification (including `reduce-complexity`'s hot-path layout and
performance gate when performance is in scope, and regenerating any touched
`.reference` files by running the tests).

## Step 5 — One report

- The tree state in one line: what was applied, which files changed (noting
  deleted files and `<base>` files returned to zero diff), and the
  verification result.
- Challenged decisions at the top when any prescribed mechanism from prompts,
  notes or reviews was falsified.
- The whole-change findings and questions: a part that may not belong, a
  simpler way across files.
- The `reduce-complexity` findings in its report structure.
- The `humanize` report: what changed and why, PR tests pruned or merged,
  comment lines before and after, and the reason of each comment kept, in a
  few words, file by file.
- What was not covered: a group whose report you could not check, a file
  with no group.

## Without subagents (non-authoring contexts only)

Only when **this context did not write or edit the change** — for example, a
fresh review session on a host with no subagents, or a fresh session judging
a single-group diff — judge the groups yourself, one after another, with the
same brief, then run the Step 4 merge, orphan sweep and verification once at
the end. An authoring context never uses this fallback.
