---
name: humanize
description: >-
  Reduce unnecessary code and comment lines so reviewers can understand and
  verify a change without the author's agent history. Use whenever writing or
  modifying code a human will review — a PR, a
  patch, a commit on a shared branch — and when cleaning up an existing diff on
  explicit cues like "humanize this", "this looks AI-generated", "AI slop",
  "reviewers keep flagging generated code", or "clean this up before I open the
  PR". Applied to an existing diff it fixes the code by default and reports what
  changed; on a change of several files, `clean-change` runs it over each group
  of related files in parallel. Keeps a comment only for a reason it states, so
  history, process and benchmark narration goes; removes planning leftovers and
  unexplained labels while preserving behavior; leaves code shape to
  reduce-complexity. States each contract once at its owner, with one term
  per concept. Keeps comments, commit messages and PR text in plain
  sentences. Honors required AI disclosure.
---

# Humanize: meet the reviewer's bar

Make the change understandable and verifiable by a reviewer who knows the
language and relevant domain but has none of the author's prompt, plan, or
conversation history. Reduce unnecessary code and comment lines. Preserve
behavior, established terminology, and the facts needed to assess correctness.

The reviewer should find necessary context in the diff, repository, and change
description. Put explanations needed for later maintenance near the relevant
code or in its existing documentation. Remove the authoring story; retain
verified constraints and decision reasons that still matter.

Never hide required AI disclosure or introduce deliberate imperfections to
make code look human. Clear code may need no changes.

## Two modes

**Write mode** — the default whenever you are authoring or modifying code.
Every rule below applies as you write. There is no extra workflow; the bar is
simply the bar.

**Fix mode** — the user points you at an existing change ("humanize this
diff"). Scope is the change set they name; when they don't, use the working
tree plus the current branch's diff against its merge base with the integration
branch, and ask if that's ambiguous. Fix the code directly, then report what
changed. Preserve existing behavior, including failure behavior, unless the
task authorizes a behavior change. Report newly found bugs separately when
they are outside that scope. Keep cleanup within the named change; avoid
unrelated reformatting or refactoring.

**The guardrail governing both modes:** never delete a guard or a branch
solely because it looks generated. Verify it is actually dead or redundant —
read the caller, the type, the test — before removing it. If you cannot
verify, leave it and say so. Comments work the other way round: retention
requires a reason (*Comments*). A true comment is not thereby a needed one.
Delete a redundant comment without adding a replacement. Never invent a
rationale to justify keeping code or a comment.

## What it looks for

- **Comments.** Every comment the change adds or edits stays only for a
  reason it states (*Comments*). History, process, measurements and pointers
  to tests are never a reason.
- **Contracts.** Each guarantee the change gives is stated once, at the
  unit that gives it, where a reader of any consumer will look (*Where a
  fact belongs*).
- **Names.** One plain term per concept, in the code and in everything a
  user sees, and names that say what the thing is (*Naming*).
- **Tests.** One thing per case, with the least setup, and a test at the
  unit for each contract no whole-system run can isolate (*Tests*).
- **Prose.** Comments, commit messages and PR text in plain sentences
  (*Plain sentences*).
- Anything else a careful engineer of this project would not have written,
  with the evidence that says so: the neighbors' convention, the project's
  docs.

## Read the neighbors first

Before writing or judging anything, read the surrounding code: naming style
(including terse abbreviations), error-handling idiom, comment density, test
structure, file organization. Follow explicit project conventions, then the
surrounding code. Where a rule here gives a number, treat it as a fallback;
correctness and necessary explanations take priority.

**Reuse before write.** Before adding a helper, search for existing code that
already does the job — search for the operation and check what the neighboring
modules import.

## Comments: retention requires a reason

Every comment the change adds or edits is suspect. It stays only for a
reason it states: name the reason, or delete the comment. Zero new comments
is a valid result, and code you write gets sparse comments.

A comment stays when it states one of these, which the code cannot say:

- **A reason:** why the code is this way, including why an unusual construct
  is there (a forced inline, a copy, a reset, a fixed stride). "Fixed-size
  copies, because a `memcpy` of a runtime size is a libc call per row."
- **A contract:** an invariant, a unit, a range, ownership, thread safety,
  or what an older or newer peer or a stored format sends or reads.
- **A hazard:** what breaks for the next person who changes the code ("must
  run before `flush`, or the writer deadlocks").
- **An outside fact:** a spec, an issue that explains a workaround, an
  upstream quirk.
- **A summary** of a block, coarser than its code. Dense algorithms or
  regexes may need one; API documentation still describes its contract.

These are never a reason. A comment made only of them goes; a comment that
also states a reason keeps only that reason:

- the history of the change: what the code did before, what was tried, why
  it changed (*Where a fact belongs*). What an older or newer peer still in
  the field sends or reads is a contract, not history.
- the work: the review, the pull request, a follow-up, who asked for it ("as
  requested", "updated to fix the issue").
- a measurement: a benchmark result, a timing, a speed-up. The numbers
  belong in the PR text; the mechanism stays only when it is a reason. "16
  slots cost 14% more per row than 32 slots" goes.
- a pointer to a test from code that is not a test ("covered by
  `03442_...`").
- what the name, the condition, the type or the called function already
  says.
- a fact stated where the value is computed, in the callee, or in another
  comment.
- a stale fact: a mechanism a later commit replaced, a symbol the final tree
  no longer has, a false claim. Search before you call it stale; correct a
  false claim that a reason still needs.

Banned outright: placeholder comments ("implement as needed"), section
banners, ownerless TODOs (use `TODO(name)` where the repo does).

A comment that stays keeps only the sentences that carry its reason, in a
line or two where it can, and never more words than its code. A block over
about 40 words almost always carries more than its reason. Improve an
unclear name or expression before adding prose to explain it. Match the
file's comment density; when the neighbors give no signal, aim for fewer
than ten added comment lines per diff. Do not move narration into
docstrings, a README, or PR text to reduce the count. Test comments follow
*Tests*.

**Where a fact belongs.** A useful fact still needs the right home. Before
you keep or rewrite a comment, check whether its fact already lives where a
reader of that line will look:

- **The owner.** A contract (a guarantee, a range, a layout, an order of
  calls, a lifetime, what may run at the same time) belongs at the
  declaration of the unit that gives it: its class or function comment,
  its header. A reader of any consumer looks there. A contract stated only
  at one consumer, in a test, in the PR text or in a review reply is
  missing for the next reader of the code. State it at the owner once, in a
  line or two, and delete the copies. Write only what the code verifiably
  gives; a guarantee you cannot verify is a question for the author, not a
  comment. In fix mode this is one of the few comments to add, and the
  report says what readers were missing.
- **The callee.** Read the name and doc comment of the function the line
  calls. If they already say why the call is made, a call-site comment
  repeats them: delete it. Put a missing fact on the callee once, not on
  each caller.
- **The commit message.** A comment that tells the story of the change — the
  bug it fixes, the cause of that bug, what the code did before, what a
  version of it that no longer exists "would" do — is a commit-message
  sentence.
  Delete it when the commit message or PR text already says it, and move it
  there otherwise. Two tests. Would the sentence make sense to a reader who
  never saw the pre-change code? An account of the old behavior does not.
  Does it say more than why the line was added? The cause of the bug does
  not, even written as a present-tense fact: `git blame` leads to the
  commit that states it. A hazard for the next person to edit the code
  ("must run before `flush`, or the writer deadlocks") passes both.
- **The sibling.** When the change makes one arm of a branch do what its
  sibling already does without a comment, a comment on that arm marks a
  difference that no longer exists. Delete it, and note that the arms may
  now merge.

Run the checks on the whole comment first, then again on whatever a cut
leaves. The sentence that survives a cut is a new comment and needs its own
reason to stay. "Nothing near this line says so" is not that reason when
the owner, the callee, the commit message or the sibling says it. Nor is "the line
looks unnecessary without it": when a test fails without the line and the
commit message says why it is there, the line needs no defense in a
comment. A fact stays only when it is one of the reasons above and no check
finds it anywhere else.

Explain another module's internals (how it casts, compares, caches) by
naming it, not by retelling it; a retold mechanism goes stale without anyone
noticing.

**A reviewer who calls a comment confusing has not asked for a longer one.**
First check whether the code reads correctly without it: the callee's name,
a better local name, a simpler branch. If it does, delete the comment; that
answers the review too. Rewrite it only when a reader would otherwise get
the code wrong and no other place tells them (*Where a fact belongs*), and
then make it shorter, not more detailed. A review ask
about a comment's wording constrains the wording if the comment stays. It
does not require the comment to exist.

Do not delete useful context to meet a count, or pack it into unreadably long
lines. A comment increase needs a concrete explanation of what readers were
missing. When an existing fact is unclear, investigate before cutting it.
Verify factual claims in new or rewritten explanations against the code,
tests, requirements, or documented constraints. A verified claim must still
pass *Where a fact belongs*.

Before:

```python
# Loop through all the users and check each one
for user in users:
    # Suspended accounts retain their slot for 30 days.
    # We must skip them here rather than evicting them.
    # Skip inactive users
    if not user.active:
        continue
        ...
```

After:

```python
for user in users:
    # Suspended accounts keep their slot for 30 days; skip without evicting.
    if not user.active:
        continue
        ...
```

Four comment lines became one; the existing retention rule survived.

## Plain sentences

Every piece of prose the change carries — comments, docstrings, the commit
message, the PR text, and the fix-mode report — gets read by people who did not
write it, and often by people who do not read English as a first language. A
sentence a reader has to parse twice is the same defect as a narration comment:
the writer saved effort and charged the reader for it.

- One idea per sentence: 20 words where you are telling the reader to do
  something, 25 where you are describing.
- Keep each word next to the word it depends on. Difficulty comes from that
  distance, not from length — never split a subject from its verb with a
  clause. A long, straight sentence is fine.
- Start with what the reader knows and end on the new point, as a main clause.
  A point trailing in `..., which is what ...` sits in the sentence's weakest
  spot; cut it loose and make it the next sentence.
- No noun stack longer than three words. Name the actor and use the active
  voice.
- Use the repository's established terminology and ordinary words. Check
  unfamiliar terms as described under naming below.
- Plain is not shorter and never vaguer. Simplify the sentence, never the
  content — a good rewrite is often longer.

Before:

```text
// The value returned by the lookup is used by two consumers that both mutate
// it, which is the reason we hand back a copy here rather than the cached
// object itself.
```

After:

```text
// Both callers mutate what they get, so hand back a copy.
```

For prose outside the change — a Slack message, a mail, a review reply — use
the `plain-prose` skill where it is installed. It carries the full rules, the
per-rule tests, and the research the numbers come from.

## Code shape belongs to reduce-complexity

Redundant handlers and fallbacks, dead branches, speculative parameters,
wrappers that add nothing, leftover diagnostics: on an existing change these
are `reduce-complexity` findings, not this skill's, and this skill does not
edit them. In write mode the same bar applies as you write. Leave no remnant
of an abandoned approach; prefer an existing mechanism over a new one and a
short function over a class; handle the boundaries callers need (empty input,
absent values, errors they must see); keep a broad catch or fallback unless it
is proven redundant. Do not add missing guards as a style cleanup.

Never, in any mode:

- cast to `any` (or the language's equivalent) to silence a type error
- weaken or rewrite a test so broken code passes
- mask a race with sleep/setTimeout
- mock a service or API that does not exist
- delete a failing method instead of repairing it

## Naming

- Search unfamiliar names and terms in the code and documentation. Keep
  established domain terms, repository concepts, and conventional abbreviations
  when they are precise. A term is not wrong merely because you did not know it.
- Replace labels whose meaning exists only in the prompt, plan, or conversation
  with names describing their current role. For example, replace a planning
  label such as "phase-two envelope" with the actual object or operation.
  Documented protocol phases or compatibility versions may be real concepts;
  check before renaming them.
- When a necessary new concept has no established name, choose a descriptive
  one and explain its contract once near its definition. Avoid a glossary or
  extra prose for a label that can simply be replaced.
- Names state what the thing is in the domain's terms — neither
  `total_user_input_character_count` nor `data2`. No meaning-free `Manager`,
  `Handler`, `Helper`, `Util`, `Service`, `Info`, `Processor` (unless the
  codebase already uses them).
- Mirror the neighbors' idiom: their abbreviations, their ordering, their file
  layout — not generic best practice.
- One concept, one term. When the change uses two terms for one thing
  (`isSingleton` and `refWordIsInline` for a row stored in the cell word),
  pick the one that says what the mechanism does — not the one used more
  often, and not the one in the PR text — and use it in every name, comment
  and message the change adds.
- The same holds for what a user or operator sees: settings, metrics and
  events, plan and log output, error messages, docs and file names. List
  every name the change gives one feature across them. Two terms for it,
  or a term that differs from the code's, is a finding, and so is one
  event, counter or status that covers several distinct outcomes: a reader
  of it cannot tell which one happened. These names are cheap to change
  only before the first release. A public name is the author's decision:
  report the list and propose one term; rename internal names yourself.
- A setting's or option's description says what the user controls and what
  they will observe. How the code does it stays in the code: an
  implementation detail in user documentation becomes a promise.
- A rename that makes a name say what the thing is in the project's terms is
  welcome (`stored_columns` for a table of blocks becomes `stored_blocks`),
  and so is any other edit that makes the code read better while behavior
  stays.
- Finish every rename: an old identifier left in a string, a doc, a log
  message or a missed call site.

## Tests

A test checks one thing with the least setup: one case per code path, not
every type or spelling the code accepts. A SQL test treats the server as a
black box: its header says what behavior it checks, never which classes
implement it. A test comment says what the statement checks and the result to
expect; those comments stay. Make the output label itself the way the project
does (a `SELECT 'what follows';` line before a group of queries), so a reader
of the reference file knows what each line is; regenerate the reference only by
running the test. No assertion padding. The *Never* list above binds test edits
too.

A contract of one unit (a layout, a boundary, equal results from two paths,
a bound, termination) that no whole-system run can isolate gets a test at
that unit. A whole-system test passes through such a contract, and another
path can hide its failure. A project's preference for end-to-end tests is
about behavior a user can see and does not remove this test. In write mode,
write it. In fix mode, list each such contract that has no test at its unit
in the report; adding the test there is the author's call.

In fix mode, split tests by origin:

- **Pre-existing `<base>` tests** (and `<base>` checks inside edited test
  files) are untouchable: never remove or weaken a `<base>` test case, query or
  assertion.
- **New tests added by the PR** answer to the same one-case-per-code-path bar
  as write mode. Fix mode may:
  1. Delete construction-wave unit tests or early functional tests once
     end-to-end tests in the PR cover the same code paths, honoring repository
     conventions (such as `AGENTS.md` preferring `.sql` functional tests over
     `gtest` unit tests). Never delete a unit test that isolates a contract
     of its unit or checks a path end-to-end tests cannot reach: "an
     end-to-end test runs this code" does not cover it.
  2. Trim cross-product type, join-kind and option matrices down to one case
     per distinct code path: verify in code that the cut rows hit the same
     branch or instantiation family as a kept row, and keep every boundary case
     (`NULL`/`Nullable`, empty, single-row, multi-block, overflow, fallback,
     compatibility).
  3. Merge sibling new test files added in the same PR (`diff-filter=A`) when
     they duplicate heavy table, fixture or template setup for the same
     feature, keeping every distinct case and deleting the duplicate file.

Never delete the sole test for a changed code path, and never weaken an
assertion on a kept test case (for instance turning a positive count or exact
result check into a looser match). In the fix-mode report, list each deleted,
merged or trimmed PR test with the kept test that covers its code path.

## Verify before it ships

Exercising the change is part of the bar. Generated code now looks idiomatic
even when it is wrong, so reviewers escalate from style to logic — and logic is
where it fails.

- Exercise the affected behavior with checks appropriate to the change. When
  removing guards or fallbacks, check those error paths too; a passing suite
  alone does not prove that behavior stayed the same.
- Confirm every API you call exists in the version this project actually pins —
  open the dependency's source or docs; memory is not a source.
- Report what ran and any limits. Do not create tests that merely enforce the
  rewritten wording or mirror the implementation.

## Commits, PR text, and the disclosure gate

- Commit subject: one short imperative line naming the change, in the
  repository's existing style (read the recent history). Body, when needed:
  prose explaining why — no bullet scaffolding, no "This commit…", no emoji.
- Independent changes go in separate commits, not one mega-diff.
- PR description: what the reviewer needs and why the change exists, in prose,
  under ~2,500 characters. No emoji, no header-and-bullet scaffolding on small
  changes, no politeness filler.
- No unsolicited design notes or summary files. Update existing documentation
  only when needed for the authorized change. Files end with a newline.

**The disclosure gate:** before writing trailers or PR text, check the
project's contributing docs for an AI-contribution policy.

- Disclosure mandated (e.g. an `Assisted-by:` trailer) → include it. Removing
  mandated attribution is prohibited, full stop.
- AI contributions banned → stop and tell the user instead of polishing the
  change.
- Policy silent → follow the user's and the tool's own defaults.

This skill governs quality; it never conceals provenance.

## Final review: fresh eyes

Re-read the full diff with only the context available to a reviewer. Can you
explain the behavior change, the reason for each non-obvious choice, and how to
check correctness from the diff, repository, and change description?

For substantial changes, use a fresh reviewer or subagent when available.
Give it those artifacts without the authoring conversation or your expected
explanation. Ask it to identify missing context and unexplained terminology.
Repair concrete gaps; do not add commentary merely to anticipate every possible
question. If you review it yourself, do not claim an independent check.

The closing checklist:

- every comment kept states a reason; none tells history, process, a
  measurement or a test pointer
- no comment repeats the callee's doc or the commit message, or tells the
  story of the change; what a cut left behind was checked again
- in write mode, every added construct serves the final implementation, not
  an abandoned plan
- each contract the change gives is stated once, at its owner; none lives
  only at a consumer, in a test or in PR text
- one term per concept, in the code and in what users see
- names and explanations make sense without the author's private context
- prose reads as short, one-idea sentences in ordinary words
- behavior preserved, or authorized changes identified and verified
- `<base>` tests untouched; any pruned or merged PR-added tests verified to
  keep full code-path and boundary coverage with unweakened assertions
- every called API verified against the pinned version
- untouched lines untouched
- collateral within bounds; no stray files
- disclosure policy honored

In fix mode, briefly report what changed and why, any PR-added tests pruned,
merged or trimmed (naming the surviving test for each path), the checks run,
and anything left unresolved. Name the reason of each comment kept, in a few
words. When comments changed, report comment lines before and after in the
cleanup scope, including docstring and block-comment prose. Count text lines
rather than delimiters alone; preserve required notices. Explain an increase
by the missing information it supplies. List authorized behavior changes
separately. Do not produce a separate report file unless requested.
