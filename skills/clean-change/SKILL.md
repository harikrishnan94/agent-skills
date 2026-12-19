---
name: clean-change
description: >-
  Run humanize and reduce-complexity over a change of several files, with
  parallel read-only subagents in two phases. The first phase records the
  contracts each group of files defines, relies on or changes. The second
  gets every contract and reviews groups of files formed around them: is each
  contract right, who owns it, is each abstraction sound, concise and in the
  right component and layer, is there a simpler alternative, and every
  concern of both skills on every hunk. Only the problem the change solves is
  fixed; its solution is open to challenge. The main agent resolves conflicts
  and applies the edits once. Use when asked to run both skills on a PR, a
  branch or a diff ("run reduce-complexity and humanize on PR N", "clean up
  this branch before review", "simplify and humanize this PR", "file by
  file"), or either skill on a change that spans more than one group of
  files. Fixes by default; asked a question or told "report only", it reports
  without editing. Not for writing new code.
---

# Clean change: both skills, two phases, one group of files per subagent

An agent-written change should need no cleanup round from its reviewer.
`humanize` says what a reader should find in comments, names, tests and
prose; `reduce-complexity` says what the design and the code should not
carry. This skill covers a change of many files without losing depth or the
whole picture:

- **Phase 1** records the contracts of the change, one group of related
  files per subagent. A contract is a property one piece of code gives and
  another relies on;
  [references/contracts.md](references/contracts.md) defines the kinds and
  both phases' work.
- **Phase 2** gives every contract to a fresh set of subagents. Each one
  checks the contracts of its files, then judges every hunk of them against
  every concern of both skills.
- The main agent keeps what only the whole change shows.

Run both skills unless the user names one; then use only that one's
concerns, and everything else stays the same.

## What is fixed and what is open

Only the problem the change solves is fixed:

- **Fixed:** the problem (what is slow, broken or missing today, and for
  whom), and what works at `<base>`: query results, formats, existing
  settings and interfaces, and the speed and memory of the cases the change
  does not aim at. No input may be worse off than at `<base>` because the
  new code declined, failed or was not chosen.
- **Open:** the solution, its design and its implementation. That covers
  every component, contract, name, setting, default, event, threshold and
  test the change adds, and every decision made on the way: a mechanism the
  prompt named, a shape a reviewer asked for, a path ruled out earlier, a
  choice the author measured and accepted. Each is a claim to check. Where a
  simpler alternative exists, propose it.

State this in every brief, in these terms. Never pass a decision of the
author's on as a rule for the reviewers.

**Never self-review in the authoring context.** This skill must run from a
context that did not write or edit the change — spawning fresh read-only
group subagents from the top-level orchestrator. If this skill is invoked
inside an authoring worker or delegated run that just wrote the code and
cannot spawn fresh subagents, stop and hand back to the parent (`clean-change
not run: authoring context cannot spawn a fresh reviewer`) instead of judging
your own code inline.

## Step 1 — Scope, the problem and the whole-PR map (the main agent)

1. Fix the scope as `reduce-complexity` Step 1 says: the base commit, the
   head, and the file list (`git diff --name-status <base> <head>` and
   `--numstat`).
2. Read once: the PR title and description, the linked issue, the review
   threads, the commit messages, and the repository's conventions
   (`AGENTS.md`, `CLAUDE.md`, contributing docs).
3. Write the two-bucket record once (`reduce-complexity` Step 2):
   - **Problem (fixed):** the goal in one sentence, what any solution must
     do, and what works at `<base>`, each line marked claimed or verified.
     For each thing at `<base>` that the change switches off, defers or
     replaces, say what `<base>` does there, so that reviewers can compare
     every path of the new code with it.
   - **Solution (open):** the approach, and each mechanism, name, setting,
     threshold and decision the PR text, the commits, the review threads or
     the prompt present as settled, with its stated reason and evidence —
     each marked to challenge against `<head>`. A measurement covers the
     workloads it ran: record what it measured, not that the matter is
     closed.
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

## Step 3 — Phase 1: one read-only subagent per group records its contracts

Start one subagent per production group, all in one message, and wait for
every report. Never start them in the background and end your turn, and
never pass the authoring conversation into a subagent's brief. The test
group has no phase 1 subagent.

A phase 1 subagent only records. It judges nothing and proposes nothing. It
is read-only: it never edits, stages, commits or pushes in the user's tree.

Its brief, in full:

- the base and the head, and how to read its files there (`git show
  <head>:<path>`, `git diff <base> <head> -- <path>`; the working tree when
  the change is uncommitted);
- its files, with the lines each adds and removes, and the other groups
  with their files, so it can name where a part of a contract lives;
- the problem bucket of the record, and one paragraph on what the change
  builds, stated as the author's description;
- the absolute path of
  [references/contracts.md](references/contracts.md) (resolve symlinks),
  to read first: *What a contract is* and *Phase 1: record*;
- the task: record every contract its files define, rely on or change, with
  the unstated and the missing ones, then the terms and the open ends;
- what to return: the entries in the form *Phase 1: record* gives, and
  nothing else.

A change of one or two groups with under about 300 changed lines skips this
step: its phase 2 subagents record the contracts of their files first, then
review.

## Step 4 — Merge the ledgers and regroup by contract

When every phase 1 report is in:

1. **Merge** them into one ledger with one entry per contract. Two groups
   often record the two sides of one contract, where one defines it and the
   other relies on it: make that one entry and keep every `file:line` of
   both. Give each contract an id (`K1`, `K2`, ...). Keep the unstated and
   the missing ones. Drop nothing and judge nothing: an entry that looks
   wrong is for phase 2 to check.
2. **Add what only the merge shows:** the contracts with parts in several
   groups; a contract one group relies on that no group defines; an open
   end of one group that another group's entry answers, and one that none
   does; one concept under different terms in different groups.
3. **Save** the ledger as a file in a scratch directory outside the user's
   tree, so that every phase 2 subagent reads the same full text.
4. **Regroup.** Phase 2 groups follow contracts where that fits better than
   file stems:
   - The files that hold the parts of one contract go in one group.
     Contracts that share files form one cluster.
   - Every changed file has exactly one home group, whose subagent judges
     every hunk of it. A file with parts of several clusters goes where
     most of its changed lines belong. A file with no contract stays in its
     Step 2 group.
   - Every contract has exactly one group that checks it: the group with
     its owner, or with most of its parts. That subagent reads the
     contract's other files too, in whichever group they are.
   - Keep a group to what one subagent can judge hunk by hunk, about 1,500
     changed lines. Split a larger cluster between two contracts, never
     through a file.
   - The test group stays as Step 2 built it.
   - When the Step 2 groups already hold each contract in one group, keep
     them.

## Step 5 — Phase 2: one fresh read-only subagent per group reviews it

Start one fresh subagent per phase 2 group, all in one message, and wait for
every report. None of them is a phase 1 subagent, and none gets a phase 1
conversation: they get the ledger file.

A phase 2 subagent is read-only: it reads and reports, and never edits,
stages, commits or pushes in the user's tree. It may build a prototype in a
scratch directory of its own (`reduce-complexity` Step 7). It reads callers,
callees, tests and any other code it needs, starting from its own files.

The brief is all a subagent knows, so give each one in full:

- the base and the head, and how to read its files there;
- its home files, with the lines each adds and removes;
- *What is fixed and what is open*, in the terms above, and the two-bucket
  record. The brief states facts and where to look; it never pre-judges a
  comment, a guard or a design choice ("this one tells history", "cut
  this", "the author settled this");
- the path of the ledger file, to read in full; the ids of the contracts
  this group checks; and the ids that touch its files and are checked by
  another group, with that group's name;
- the **whole-PR structural map** (calling out every single-importer new
  header and small-diff `<base>` file in or bordering its group so the
  subagent tries to eliminate those diffs completely), the Step 1 notes,
  the repo conventions (`AGENTS.md`), and the lines of the PR text, issue
  and review threads that bear on its files;
- the absolute path of each skill's `SKILL.md` and of
  [references/contracts.md](references/contracts.md) (resolve symlinks),
  to read in full before anything else;
- the task, in this order:
  1. for each contract it checks, the seven questions of *Phase 2: check*:
     is it right on every path, is it stated where it is
     defined, who owns it, what checks it, is its abstraction sound and
     concise, is it in the right component and layer, is there a simpler
     design;
  2. every hunk of its home files against every concern of the named
     skills (each skill's *What it looks for*; for `reduce-complexity`,
     Steps 5 to 7 on its files, including trying to overturn every
     mechanism and decision of the solution that touches its files);
  3. skip scope, the record, applying and the report, which the main agent
     does;
- for the test group, instead of item 1: which PR test isolates each
  contract of the ledger, and which contracts only a whole-system test
  reaches; then pruning superseded construction-wave unit tests, trimming
  cross-product matrices, and merging duplicate-setup new test files
  alongside comment and label checks. A unit test that isolates a contract
  is never pruned;
- what to return, below.

Each phase 2 subagent returns:

- one entry per contract it checks, in the form *Phase 2: check* gives:
  holds, broken or question, the trace, the findings and the decisions for
  the author; and each contract it added to the ledger;
- every required change as `file:line`, the skill and the concern, the
  evidence, and the exact old and new text; a change outside its own files
  (a call site of a rename, a `<base>` interface field no longer needed, the
  same fact commented elsewhere) is marked as outside;
- for `humanize`, each comment it keeps with its reason in a few words, and
  each pruned, merged or trimmed PR test with the kept test covering its
  path;
- for `reduce-complexity`, its checks on the mechanisms and decisions of
  the solution (kept or overturned, with evidence) and its dropped
  candidates with what killed them;
- anything that bears on the whole change or unlocks cuts in other groups: a
  part that may not belong, code that copies another group, a simpler way
  across files, or symbols in other groups that become dead if a caller here
  is simplified.

## Step 6 — Merge, apply, and sweep second-order orphans

When every report is in, check each finding yourself: re-read every cited
`file:line`, and re-run `reduce-complexity`'s four Step 6 tests on its
findings. For a contract reported broken, follow the reported path through
the code yourself. A break you cannot follow becomes a question. If a
subagent failed to return, start one fresh replacement subagent for that
group (or judge it yourself only if this context did not write the code).

Then resolve conflicts:

- two edits on the same lines: re-read the lines, keep the edit from the
  group that owns the file, and fold in what the other one wanted;
- an edit on code another finding deletes: drop it;
- a cleanup edit against a contract finding (it deletes a check the
  contract needs, or moves code away from the contract's owner): the
  contract finding wins;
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
comment and prose edits. A contract finding that only moves code to its
owner, states a contract there or adds an assertion applies under the same
gate as an internal restructure. A broken contract, a new or renamed public
name, and anything else that changes behavior is reported, never applied.

**Second-order orphan sweep.** Deleting a construct in one group often frees
parameters, fields, single-caller headers or `<base>` interface additions in
other groups that still had a caller when the parallel subagents read `<head>`.
Before final verification, grep every symbol, field, parameter and `#include`
or import touched or removed by Step 6's structural cuts across the PR diff.
Strip newly orphaned in-diff parameters, fields, single-caller headers and
`<base>` residue — repeating once if that sweep deletes another symbol — then
run full verification (including `reduce-complexity`'s hot-path layout and
performance gate when performance is in scope, and regenerating any touched
`.reference` files by running the tests).

## Step 7 — One report

- The tree state in one line: what was applied, which files changed (noting
  deleted files and `<base>` files returned to zero diff), and the
  verification result.
- Challenged decisions at the top when any mechanism or decision of the
  solution was overturned, whoever made it.
- **Contracts**, one finding per contract and none cut to fit a count:
  the broken ones first, each with the path that breaks it; then contracts
  with no single owner or in the wrong component or layer; then unstated
  and unchecked ones; then abstractions that are not sound or not concise.
  Each says where a reviewer checks the contract today and where after the
  proposed change, and what would show that the finding is fixed. Decisions
  that belong to the code owner are listed as decisions, with the options.
- The whole-change findings and questions: a part that may not belong, a
  simpler way across files.
- The `reduce-complexity` findings in its report structure.
- The `humanize` report: what changed and why, PR tests pruned or merged,
  comment lines before and after, and the reason of each comment kept, in a
  few words, file by file.
- What was not covered: a group whose report you could not check, a file
  with no group, a contract no subagent checked.

## Without subagents (non-authoring contexts only)

Only when **this context did not write or edit the change** — for example, a
fresh review session on a host with no subagents — do both phases yourself:
record the contracts of every group first and write the ledger, then judge
the phase 2 groups one after another with the same brief, then run the Step
6 merge, orphan sweep and verification once at the end. An authoring context
never uses this fallback.
