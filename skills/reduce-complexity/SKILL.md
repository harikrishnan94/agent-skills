---
name: reduce-complexity
description: >-
  Structural review of an in-progress change — a PR, a feature branch, or a
  commit range — for complexity it does not need. It first fixes the problem
  the change solves (from the user, the PR, the issue, the commits and the
  tests) and treats the solution as open. Then it looks for a simpler, more
  boring and shorter way to solve that problem, for contracts with no single
  owner or in the wrong component or layer, and for residue left while the
  change was built. On a change of several files, `clean-change` runs it
  over groups of related files in parallel. Told to "reduce complexity",
  "simplify this PR", or "clean up this branch before review", it applies
  the proven-safe simplifications by default and reports what changed; asked
  a question — "did this change accrete cruft", is there a simpler way to do
  this — or told "report only", it reviews without editing. Not for
  comments, names or test prose (humanize) or a general bug hunt (code
  review).
---

# Reduce complexity: reach the same intent with less

You are reviewing an in-progress change to find where it could be expressed
more simply. There are three ways that happens, and you look for all of
them:

- **The approach.** The change takes the long way while a shorter path
  exists: something the repo, its libraries or its platform already
  provides, or a fix where the problem starts instead of at every consumer
  (Step 3's moves).
- **The contracts.** A property one piece of the change gives and another
  relies on (a rule, a layout, a hand-over, a bound) is written at several
  sites, kept by callers, stated nowhere, or placed in a component that
  should not know it. A reviewer must then read every site to check it, and
  the next change breaks it (Step 5, *Contracts and placement*).
- **The residue.** Fixes that got an incrementally built change working were
  never folded back into the design: dead arms, adapters between its two
  halves, leftover scaffolding.

Four properties govern everything below:

- **Problem fixed, solution open.** Every verdict is relative to a written
  intent record that separates the problem the change solves from the
  solution it chose (Step 2). Only the problem is fixed. Every component,
  contract, helper, flag, layout, name, threshold and decision of the
  solution is tested against the final branch state, whether the prompt
  named it, a reviewer asked for it, an earlier pass ruled the alternative
  out, or the author measured it and accepted the cost.
- **Fix by default, evidence-gated.** An imperative invocation auto-applies
  what clears Step 8's gate, including proven internal restructures and
  internal approach wins; a question or an explicit "report only" makes the
  run read-only (Step 8 tells them apart): the user's tree does not change,
  though a scratch-copy prototype (Step 7) is still allowed unless the
  caller or the user forbids running code.
- **Base-commit-scoped.** Findings and applied edits live in the diff
  against an explicitly established base commit (Step 1), not the codebase
  at large, except the few forced lines Step 8 bounds and an approach
  finding's fix location where the problem starts (the loader, the schema).
- **Structural.** This skill judges how the change is put together, down to
  a single handler, branch, struct layout, file split, or redundant
  PR-added test. Comments, names and test prose are `humanize`'s, and a
  general bug hunt is code-review tooling's. A contract of the change that
  some path breaks is still a finding here: it shows that nothing owns the
  contract.

## What it looks for

Over the whole change:

- **Does each part belong in this change?** A part that serves its own
  requirement, such as a second optimization or an extra mode, may still not
  belong here. It becomes a question, never an edit (*Hard rules*).
- **Is there a simpler way to solve the problem?** Step 3's sketch, judged
  against the verified requirements of the intent record. The design is
  open, not only its details.
- **Is it fixed where the data is right?** Step 3's move "Fix it where the
  problem starts".
- **Does each contract have one owner?** One unit that states it, keeps it
  and can be tested alone, so that a reviewer checks it in one place.
- **Is each new abstraction sound, concise and in the right component and
  layer?** Sound: it keeps its contract on every path, each exit included.
  Concise: it has no state, mode or input its job does not need. Right
  place: the component that owns the data owns the rule, and a dependency
  points from the user of a thing to its owner.

In the code: the shapes of Step 5, in five groups. Design includes a public
surface larger than its job. Contracts and placement cover owners, hand-overs
and layers. Leftovers include state that only one kind of build reads. Then
structure, and C++.

Anything else a senior reviewer of this project would ask to change in how
the code is built is in scope too, when it clears the same evidence gate as
a listed shape (Steps 6 and 7).

## Four words, defined

The goal is a version of the change that is simple, boring, short and, when
the problem allows, elegant. Each word has a test, and its counts go into
the Step 3 ledger. A claim that cannot pass its word's test is taste, and
taste is not a finding.

- **Simple** — fewer concerns braided together, less new state, and fewer
  obligations on callers and modifiers, for the same intent. Two concerns
  are braided when they share mutable state or control flow, or when
  understanding one new unit means reading another. New state is a value
  that outlives one call or is shared between units; a local variable is not
  state. An obligation is an ordering constraint, precondition or implicit
  invariant a caller or modifier must respect: code that is easy to misuse
  is complex, however short. Test: under the diff and under the alternative,
  count braids, new state and modes, interacting branches, caller
  obligations, the cases a reviewer must check, and the sites a reviewer
  must read to check one contract of the change. The alternative is
  simpler when it is lower on at least one of these counts and higher on
  none, even with more units. Not simple: fewer lines, fewer functions,
  something that feels familiar, or complexity moved to callers, config, or
  a later PR.
- **Boring** — the lowest rung of this ladder that does the job. Lowest is
  calling something the repo already has that does the job: a helper, a
  module, a constraint. Then a plain language construct or standard-library
  facility from the repo's pinned language version (such as C++20/23
  `[[no_unique_address]]`, `requires`, `if constexpr`, `std::span`); a
  dependency or platform the repo already runs on (its database, its
  framework); a pattern the repo already uses; then new code, which includes
  the diff's own new helpers, base structs and abstractions; and last a new
  dependency or paradigm, reflection, SFINAE/type-trait metaprogramming,
  code generation or a new concurrency primitive, whatever library it comes
  from. Test: standard constructs and stdlib calls from the pinned language
  standard need only not be banned by the repo's own conventions
  (`AGENTS.md`, style docs) — never penalize them for low grep counts in the
  repo. Every repo helper, repo pattern or third-party dependency mechanism
  carries two receipts: prevalence (two or three `file:line` uses or the
  manifest entry) and known failure modes (an existing test, error path, or
  docs account); missing either puts it on the new-code rung. Not boring:
  what you happen to know, or a common repo pattern that is itself the
  complexity.
- **Short** — the fewest elements a reader must learn. Test: count exported
  symbols, internal types/structs/enums, inheritance layers, template
  parameters, struct fields, cross-function parameters, new files, `<base>`
  files with a non-zero diff (returning a `<base>` file to zero diff lowers
  this count), dependencies, public surface and patched call sites. Moving a
  template-independent cold body out of an instantiated header into a `.cpp`
  file is exempt from cross-file symbol counts. Branches belong to Simple;
  local variables count nowhere. Never characters or lines: an alternative
  that packs more into each line, nests deeper, or inlines a named
  intermediate or small function whose body survives at the call site is not
  shorter. Inlining that also deletes work — a second pass, a duplicated
  loop, a fold-after step the first loop can do — is shorter, and simpler
  too. A type or function that gives one contract a single owner, in place
  of fields, flags or a rule repeated at several sites, is not an added
  element: it replaces them, and the sites a reviewer must read are counted
  under Simple, which ranks first. A smaller diff may be noted under
  switching cost, never as the reason for a verdict.
- **Elegant** — a restatement of the problem under which a special case or
  an error path disappears, so the argument that the code is correct gets
  shorter: an error defined out of existence, or a special case the general
  path absorbs (a sentinel node that makes deleting the list head the
  ordinary case). Test: write the list of cases a reviewer must check under
  each shape and count them; the idiom must have precedent, either a repo
  use (file:line) or a language-spec or stdlib-docs page that shows it. Not
  elegant: clever, novel, dense, reflection or metaprogramming.

When they conflict, the order is fixed. First, the full intent is met and
behavior is preserved; nothing trades against that. Then simple, then
boring, then short. An alternative wins on a word when it is lower on at
least one of that word's ledger rows and higher on none; it must also be no
worse on any row of a word ranked above it. The rung is also a gate: a
simpler version that needs a higher rung (a new dependency or paradigm) is a
follow-up question, never an applied fix. Elegant is not ranked on its own:
a restatement earns its credit through the case count and must not climb a
rung. "Cleverer" has a test too: more operations per line, deeper nesting,
names inlined away while their job remains, or a higher rung for the same
job; a shorter but cleverer version loses to a longer boring one. Repo
consistency never keeps a braided shape when the simpler alternative stays
on the same rung.

## Hard rules

These gate what reaches the report. Scan freely — collect every suspicious
candidate in Steps 3 and 5, including ones a rule will later kill;
suppression happens at the verdict and verification stages, and suppressed
candidates are listed in the report's dropped-candidates section, never
silently discarded. When a rule and an apparent finding conflict, the rule
wins.

- A guard, check, fallback, or error handler may be flagged **only with an
  impossibility proof**: enumerate every caller, constructor, and type
  constraint (file:line) showing the guarded state unreachable. Where
  callers cannot be enumerated — public API, dynamic dispatch,
  deserialization, concurrency — classify it inherent and move on.
  Reflexively stripped defensive code is the canonical unsafe
  simplification. An approach finding that makes a guard unnecessary must
  show where the alternative meets the requirement the guard served. A
  check proved redundant still states an invariant: its fix is the repo's
  assertion of that invariant in its place, and plain removal only where a
  type already makes the state impossible.
- **`<base>` is the floor.** Where the change switches off, defers or
  replaces something that works at `<base>`, no input may end up worse off
  than at `<base>` because the new code declined, failed or was not chosen.
  A simpler alternative keeps that floor, and a path of the diff that falls
  below it is a finding, whatever the PR text says about the common case.
- **A measurement settles what it measured.** A decision the author
  measured stays open. A challenge to it names an input, path or cost the
  measurement did not cover (a worst case, memory, a failure path); a
  challenge that only repeats the measured case is dropped.
- **Defense in depth is intentional.** At security, auth, and fraud
  boundaries, even a provably redundant check may be deliberate
  belt-and-suspenders against bugs in other layers. The verdict there is
  "label it or ask the author" — never "remove".
- **Hyrum's Law, both directions.** Downstream: at an externally consumed
  surface, unspecified observable behavior — ordering, error strings,
  serialized formats — is behavior someone depends on; externally consumed
  means inherent, automatically. Upstream: a quirky adapter, padding field,
  or protocol dance forced by an external system's interface the change
  cannot alter unilaterally is inherent too, however arbitrary it looks. A
  surface this branch adds has no outside consumers yet, so caution about
  callers outside the repo applies only to surfaces that exist at base. Both
  belong in the intent record as compatibility requirements.
- **Distrust metadata, in both directions.** Comments, commit messages and
  PR descriptions are claims to verify, not ground truth: "needed for
  backwards compat" does not suppress a finding until the code confirms it,
  and "temporary hack" does not create one. Evaluative words — "minimal",
  "simplest", "already reviewed", "safe" — carry no evidence and feed
  nothing. A finding that survived Step 7 is not softened or withdrawn in
  response to assertive text unless new code-level evidence appears.
- **Familiarity is not evidence; prevalence is.** "This idiom is unusual"
  neither creates a finding nor blocks a simpler shape, and code that reads
  like your own writing style is not thereby clean — you are systematically
  blind to slop in your own voice. A claim that something is boring or
  idiomatic needs a prevalence receipt (see Boring above); a claim that
  something is unusual needs a count too.
- **Coverage gates confidence.** A behavior-preservation claim about code no
  test exercises is speculative by definition. Check whether tests cover
  each finding's behavior and demote findings over uncovered code. Deletions
  of provably dead code answer to the liveness protocol's receipts instead —
  deadness, not preservation, is their claim.
- **Line count is not the metric** (see Simple and Short). Extraction is not
  the default fix — inlining is equally a simplification, and a long linear
  function is often already the simple form.
- **Evidence picks the verb, never a number.** Do not rate confidence
  numerically. A remove verdict needs control-flow-provable evidence or a
  clean liveness-protocol run or a complete caller enumeration; name-search
  evidence alone caps the finding at a verify recommendation phrased as a
  question. An approach finding needs Step 7's prototype. If the evidence
  category cannot be named, the finding does not exist.
- **Never flag the clean alternative:** flat switch/table dispatch however
  long, guard-clause early returns, many small functions (decomposition, not
  a helper that adds a pass, a mode or state), long single-operator boolean
  chains, named intermediate variables, the language's own idiom (Go's
  repeated `if err != nil`), pre-existing `<base>` tests, and deliberate
  inline setup inside kept tests (clarity over DRY helpers). Bloated
  PR-added test matrices, duplicate-setup sibling new test files, and
  superseded scaffolding unit tests are in scope (Step 5).
- **Never flag mechanical territory:** generated code, vendored
  dependencies, migrations, lockfiles, anything a linter or formatter owns.
- **Never flag pre-existing complexity as findings:** complexity the diff
  merely touches goes in its own labeled report bucket, never mixed with
  findings about the change.
- **Never decide for the code owner.** A public name, a default, a limit's
  value, or whether a measured cost is acceptable is a decision of the
  author and the component's owners. Report it as a decision with the
  options and what each costs, never as an edit.
- **Never decide the goal; you may ask whether one part belongs.** Whether
  the goal is worth having is the author's and the reviewers' call. A part
  that serves its own requirement may still not belong in this change. Ask
  about it as an open question, at most twice per report, never as an edit.
  Each question cites evidence that the part pays off little here: the
  linked issue or a benchmark says so, the part exists for a follow-up, or
  it brings its own setting, tests and public surface. Give its size in
  files and lines.

When a report looks thin, or too confident, these are the temptations,
answered:

| Temptation | Answer |
|---|---|
| "the comment says legacy / temporary" | metadata is a claim — verify in code before it creates or kills a finding |
| "nothing in the diff calls it" | the diff is not the repo — run the liveness protocol |
| "it looks like scaffolding / looks redundant" | looks-like is not an evidence category — name the commit that orphaned it or drop the candidate |
| "I would have designed it differently" | only a ledger that wins for the same intent counts (Step 7) |
| "the alternative is more elegant" | name the counted axis, or drop it |
| "the two versions are equivalent" | only an executed prototype shows that; reading both is not evidence |
| "the simpler version just skips the error / compat path" | the coverage map says no — that is a smaller intent, not a simpler change |
| "the PR says this is the minimal fix" | evaluative metadata — ignore it |
| "the author measured this and accepted the cost" | a measurement covers the workloads it ran — name what it did not cover, or drop the challenge |
| "a reviewer asked for this shape" | the ask protects a requirement; the shape that meets it is open |
| "the design is settled, only details are in scope" | only the problem is settled — sketch the design from `<base>` first (Step 3) |
| "each file looks fine alone" | a contract lives across files — list its sites before judging any one of them |

## Step 1 — Establish the change set

Fix the scope first: the diff between the current branch and a base commit.

1. **Given range.** When the caller names a commit range (`<base>..<head>`,
   as `review-pr` does), that is the scope. Do not check anything out. Read
   with `git show <rev>:<file>`, search with `git grep <pattern> <head>`,
   and pass `<base>` and `<head>` to every `git diff` and `git log` (the
   Step 2 file list, the Step 4 history, the Step 5 churn count). Never use
   the working tree or the checked-out `HEAD`, which may hold an unrelated
   branch.
2. **A fix's own hunks.** When the caller scopes you to its own uncommitted
   fix (as `watch-pr` does), the scope is those working-tree hunks against
   `HEAD`. They are the caller's edits, not the author's, so Step 8's
   dirty-file rule does not block them. Edit only inside them; what you
   notice in the author's surrounding code goes in the pre-existing bucket,
   labeled as the author's code, and is never edited.
3. **PR branch.** Find the current branch (`git rev-parse --abbrev-ref
   HEAD`) and check for an associated pull request (`gh pr view`, or the
   host's tooling). If one exists, the base commit is `git merge-base HEAD
   <pr-base-branch>`.
4. **Non-PR branch.** Derive the base: the upstream merge-base (`git
   merge-base HEAD @{upstream}`) if an upstream is set; else the merge-base
   with whichever integration branch exists (`main`, `master`, `develop`,
   `trunk`); else the divergence point from `git log --first-parent` and the
   reflog. When the user named a base or the derivation is unambiguous,
   state the base commit and the assumption and proceed; when candidates
   genuinely compete, ask — the entire review scope depends on it.

The changed lines are the primary scope. Read surrounding code, call sites,
and tests as needed — a shape that looks redundant in the diff may be
load-bearing once you see how it is used.

## Step 2 — Establish the intent

Write down what the change has to do before judging how it does it. The
intent is the problem the change solves, not the way it solves it. Read the
sources in this order. When sources disagree on scope — the goal and the
non-goals — the earlier one wins. On behavior, an executed test outranks
prose; record any conflict between the two under Assumptions and handle it
as When to ask says.

1. **The user's statement** in this invocation. It sets the intent and
   scope, and any explicit "do not edit file X" instruction bounds Step 8,
   but named mechanisms remain open (see below) and hunks it does not
   explain are still reviewed and reported.
2. **The linked issue or ticket**, as amended by intent-level decisions in
   the review thread.
3. **The PR title and description.** Descriptions go stale as a change is
   reworked.
4. **The PR's review threads**, human and bot, whenever a PR exists. Split
   every review ask into the **requirement** it protects (for example,
   "dead events must never re-enter") and the **mechanism** it prescribed
   (open: for example, a three-state helper class). The requirement is
   fixed when the problem or `<base>` behavior needs it. When only the
   chosen design needs it, it is a contract of the solution: it must hold
   while that design stands, and the design is open. An author's reply that
   accepts a cost or declines an ask is a decision of the solution, recorded
   with its reason, never a closed matter. The absence of a comment is not
   evidence that a shape is unjustified: most review-round reshaping never
   gets one. This read does not count against the handful of reads below.
5. **Commit messages** — good for what changed, weak for why. A message that
   quotes or restates the issue counts as the issue when the issue itself is
   out of reach.
6. **The tests the change adds or edits.** A test that fails at base and
   passes at head pins the intended behavior change; existing tests that
   pass at both pin compatibility. To tell which, when running code is
   allowed, fill a second scratch directory (Step 7) with `git archive
   <base>`, copy in the test files the change adds or edits from `<head>`,
   and run them there. Otherwise mark the line "unverified here": an
   unverified test outranks no prose, so a conflict with it is recorded and
   asked like any other. A change described as a refactor whose tests fail
   at base is a behavior change. Treat only behavior-level assertions as
   requirements; a test that checks an internal helper pins the author's
   mechanism, not the intent.
7. **The observable behavior change** you can read from the diff. Always
   label it inferred.

Split every prompt, design note, PR description and review thread into two
buckets before writing the **intent record** (the problem in at most about
twelve lines, the solution one line per item):

1. **Problem (fixed):**
   - **Goal** — one sentence: what is slow, broken or missing today, for
     whom, and the observable effect of solving it, with no symbol names
     from the diff.
   - **Requirements** R1..Rn — what any solution to this problem must do:
     each an input and observable SQL/API behavior (sad paths, safety and
     field data included), with its source (user / issue / PR / review /
     commit / test / inferred) and marked claimed or verified. It is claimed
     when its only sources are PR text and tests the same PR adds.
   - **Floors from `<base>`** — what works at `<base>` and must not get
     worse: pass-at-both `<base>` tests, externally consumed surfaces,
     settings and interfaces that exist at `<base>`, wire/on-disk formats,
     rollout rules, and the speed and memory of the cases the change does
     not aim at, with numbers where there are any. For each thing at
     `<base>` that the change switches off, defers or replaces, write what
     `<base>` does there: every path of the new code, each one that
     declines, fails or is not chosen included, is compared with it.
   - **Non-goals & assumptions** — out-of-scope items, any reading chosen
     where sources disagreed, and files explicitly excluded from editing in
     this invocation.
2. **Solution (open):**
   - The approach in one sentence, then every component, contract, helper,
     flag, setting, default, public name, threshold, file split,
     class/state-machine hierarchy and struct layout the change adds, and
     every path the user, the author or a reviewer asked to build, restore,
     or ruled out earlier (such as `row_list` support for single-disjunct
     mixed `ON`), each recorded with its stated reason.
   - Each decision the author made on the way, measured ones included: what
     was measured, on which workloads, and what the author concluded.

Never freeze a part of the solution into the problem: "adds a `retry_after`
parameter", "uses six policy base structs" or "builds the index in a second
pass" is the solution, and a requirement that exists only because of the
chosen design is a contract of that design. Steps 3 and 7 must try to
falsify every part of the solution against the final `<head>` state:
prescribed mechanisms, earlier-ruled-out paths and measured decisions alike.
If a simpler shape solves the problem, keeps the floors and meets the
performance bar, overturn the part: highlight the challenged decision at the
top of the report, and in fix mode apply it directly when Step 8's gate
allows and the user did not forbid editing that file in this invocation.

Then check each claim against the diff's file list and hunk headers (`git
diff --stat <base> <head>` and the `@@` lines of `git diff -U0 <base>
<head>`, not the hunk bodies). A claimed change with no matching hunk is a
phantom and goes to Open questions. The other direction — a hunk no
requirement explains — waits for Step 3, after the sketch. If the goal needs
two unrelated sentences, the change carries two intents: report the split
and judge each part on its own, never one alternative across both.

**When to ask.** If two readings of the intent, or a conflict between a
claimed source and a test, would change any intent-dependent verdict — an
approach finding, "not needed", a ride-along, a removed special case — and
an attended user can answer, ask once, before any edit, at most three
questions, each as a concrete behavior example ("after this change, an empty
upload returns 200 with no rows instead of a 400 — intended?"), never a fact
the code can answer. In an unattended or report-only run, never block:
proceed on the most defensible reading, record it under Assumptions, and
phrase every finding that depends on it as a question.

An approach finding needs at least one intent source independent of the diff
itself — the user, the issue, the description, a commit message that states
the problem, or a fail-at-base test. Intent inferred only from the diff
matches the diff by construction, and a simpler approach judged against it
is taste.

When the scope is a fix's own hunks (`watch-pr`), the intent is that fix's
purpose — the failing check or the review comment it answers — and Steps 3
and 5 judge only those hunks.

## Step 3 — Sketch the boring solution first

Before reading the diff's production code closely, design the change
yourself from the intent record and the base-commit code (`git show
<base>:<file>`). The author's shape anchors whoever reads it first, and an
alternative found after studying the diff tends to be the diff with small
edits. Write the sketch down, in your working notes, before you compare.

Search for the boring path move by move, at named places — never with an
open-ended "is there a simpler way":

| Move | Where to look | Evidence it applies |
|---|---|---|
| Something already provides it | the stdlib; the platform, database or framework the repo already runs on; dependencies in the manifest; repo helpers near the change | the API named, with the repo's existing uses of it (file:line) |
| Fix it where the problem starts | the loader, parser, schema, constructor or boundary that every consumer reads through | one place that every affected consumer passes through, shown by caller enumeration |
| Give the contract one owner | a rule, layout, computation or hand-over the diff writes at several sites or in a unit that only passes it on | the unit that defines the data or gives the guarantee, with the sites that would call it (file:line) |
| Let the data layer enforce it | constraints, unique indexes, transactions, defaults, types | the rule is a property of the data, and the store supports it |
| Delete or reuse instead of add | the requirement list | no requirement names the new construct, or an existing one already serves it |
| Data instead of code | parallel branches this diff adds that repeat the same logic and differ only in constants | a table holds the variation; a flat switch is already data-shaped, never convert one |
| Define the error out of existence | the interface where the special case or error arises | a restated normal case covers the special one |
| Make the change easy first | base-commit structure the change keeps working around | a behavior-neutral preparatory refactor, then a small change |
| Don't build it yet | generality, options, hooks | no second real use and no requirement asks for it |

Climb the boring ladder one rung at a time, starting with nothing new. When
no move fits, also sketch one radically different approach (design it
twice): another decomposition, or meeting the requirements with no new
component at all. It answers to the same ledger and the same bar.

Fill in the sketch's column of the **ledger** now and the diff's column
while you reconcile below, one row per counted element of the four words.
Simple: braids, new state and modes, interacting branches, caller
obligations, cases a reviewer must check, sites a reviewer must read to
check each contract. Boring: the rung of each mechanism
and its receipts. Short: exported symbols, internal types/structs/enums,
inheritance layers, template parameters, struct fields, cross-function
parameters, new files, `<base>` files with non-zero diff, dependencies,
public surface, patched call sites (with `.h`-to-`.cpp` cold-body moves
exempt). These counts are what the four words mean in a finding. A shape on
the never-flag list never counts against either column, in any row: flat
switch arms and guard-clause returns are not interacting branches, and named
intermediates and small functions are not extra names.

Then reconcile. Read the diff closely and compare it with the sketch. A
significant hunk no requirement explains is scope creep or a tangled
ride-along candidate. Before an approach candidate leaves this step, list
the callers and uses (file:line) of every symbol the diff adds or changes: a
caller the sketch did not account for is a missed requirement.

- A construct the diff has and the sketch lacks is either a requirement the
  sketch missed — add it to the intent record with its evidence (the test,
  caller or stored data that needs it) — or a candidate for Step 5.
- Where the sketch wins on a word (lower on at least one of its rows, higher
  on none), is no worse on any row of a higher-ranked word, and meets every
  requirement, it becomes an **approach candidate** for Step 7.
- Where the sketch wins only by dropping a verified requirement, it dies
  here; list it in Dropped candidates with the requirement it dropped.
  Where it drops only a claimed one, it becomes an open question: name the
  requirement, what dropping it saves, and ask whether this change needs it.

Most changes have no approach candidate. "No simpler approach found, and
here is what was checked" is a correct outcome, and the default for a small
diff.

## Step 4 — Read the branch history as evidence

The verdict is always on the final state, but the commit sequence is
evidence you have nowhere else: a helper, parameter, or branch introduced at
commit k whose reason had disappeared by the final commit is the accretion
signature, and hunks reworked across three or more commits or review rounds
are where it concentrates — scan those first. A branch whose commits each
patch one more consumer of the same problem is the signature of a fix at the
wrong layer.

Check that the history is real before reading it: squashing and rebasing
make commit order no longer construction order. A single-commit branch or
freshly rebased history means the archaeology is unavailable — rely on
final-state evidence alone, and never narrate a construction story the
history cannot support. History corroborates a finding; it never carries one
by itself.

## Step 5 — Scan for candidate shapes

Build an inventory of the diff — files, hunks, new symbols, new branches,
new parameters — then scan it one shape at a time, collecting without
judging (Hard rules: scan freely; judgment is Steps 6 and 7). Branches built
by iterating to green concentrate specific residue: leftover alternate
implementations, test-shaped special cases, and new modules duplicating
existing utilities.

Scan the code an approach candidate would replace too; Step 8 says why.

For diffs above roughly 50 files, don't spread attention uniformly:
prioritize the most-churned files (`git log --oneline --since=6.months
<head> -- <file>`), where complexity costs the most.

Each shape belongs to one group. A stale comment or an unfinished rename is
`humanize`'s.

**Design**:

| Shape | Detection evidence | Mechanical fix |
|---|---|---|
| Repo-relative reinvention | an existing helper, named, call-compatible | call the existing one |
| Duplicate-capability dependency | a dependency added here whose used surface an existing repo helper or the stdlib already covers | use the existing one |
| Policy strewn through conditionals | the same predicate tested at two or more new sites | decide once at the boundary |
| Special case the general path handles | a traced execution of the input through the general path, not "looks equivalent" | delete the branch or hoist it to the caller |
| Tangled ride-along | hunks no requirement in the intent record explains | recommend splitting out — never silent deletion |
| Public surface larger than its job | two or more public methods added here to a class many callers share, all for one job; or a public name only one caller's case explains | one general operation with a plain name; the steps become private or go away |

**Contracts and placement**. A contract is a property one piece of code
gives and another relies on: a rule both sides apply the same way, a layout
or format, a protocol, a hand-over, a precondition, a bound, a lifetime.
List the contracts the diff defines, relies on or changes, each with every
site that holds a part of it (when `clean-change` runs this skill, its
brief carries that list). Then scan the list, not single files: these
shapes show only across sites.

| Shape | Detection evidence | Mechanical fix |
|---|---|---|
| Contract with no single owner | one rule, layout, computation or list of cases written at two or more sites added here, or chosen by a flag passed between them; the sites (file:line) and any place where they already differ | one function or type owns it and the sites call it; a real difference becomes a named input |
| Hand-over with an open exit | a value, resource or duty passed between units in two or more steps; an exit after the first step (an early return, a decline, an exception, cancellation) that leaves the receiver waiting, holding a placeholder, or worse off than at `<base>` | one owner type holds the state and checks that it is complete; every exit goes through it; the fallback is what `<base>` does |
| Reach into another component | new code includes or calls the internals of a component whose interface does not offer the operation; the include or call, and what that component's owner would now have to keep stable | ask the owner for the operation with narrow inputs, or move the code to the owner |
| Rule in a unit that only wires | a policy, threshold or eligibility rule added to a unit whose job is to connect others; the rule could be tested with no part of that unit | move the rule to the unit that owns the data it reads; the wiring unit passes inputs and takes the answer |
| Precondition kept by callers | a function added here that throws, asserts or goes wrong on inputs its callers filter out with guards of their own, at two or more sites | the callee offers the predicate, or returns that it cannot, and callers ask it; or a type rules the input out |
| Invariant nothing states | new code relies on a property (a range, an order, "set once before use", a lifetime) that no comment at the definition, assertion or type states | state it where it is defined and assert it where that is cheap; `humanize` owns the wording |
| Encoded state | a sentinel value, a group of fields valid only together, or a flag that changes what other fields mean, added here; the readers that must know the encoding | an optional, a variant, or one struct for the group; readers test presence, not the sentinel |
| Wide input for a narrow job | a function or class added here that takes a large object and reads a few members of it; the members listed | pass those values; the unit can then be tested without the large object |
| Growth with no bound | memory, threads, a queue or retries added here whose size follows the input and that no limit, budget or back-pressure of the system bounds; the worst case in rows or bytes | charge it to the limit or tracker the system already has, or state the bound and what happens beyond it |
| Contract only a whole-system test reaches | a property of a new unit (a layout, equal results from two paths, a boundary, termination) that the change checks only through a full query or request, where another path can hide a failure | a unit test at the owner that isolates it, which needs the owner to take narrow inputs |

**Leftovers**:

| Shape | Detection evidence | Mechanical fix |
|---|---|---|
| Dead scaffolding from iteration | liveness protocol comes back clean; or consumer deleted by a later commit of this branch; references only from its own tests count as no consumers (production-dead, test-alive) | delete it — symbol and tests together in the test-alive case |
| Constant-threaded flag or parameter | every call site passes the same literal; a caller passing a variable or config/DB-sourced value makes it data, not a flag — don't flag | remove the parameter, delete the dead arm |
| Speculative hook | a parameter, option, config knob or extension point added here that no caller sets and no requirement names ("for future use") | delete it |
| Adapter between two halves of the same change | both shapes introduced by this diff | unify the shapes, delete the adapter |
| Within-diff duplication | side-by-side blocks both added here, near-identical for ~5+ substantive lines; worse when one clone was edited and its sibling was not; annotation stacks, import runs, field lists, and table-driven test entries never count | single point of truth for verbatim or rename-only clones; near-miss clones need a third occurrence before extraction |
| Development diagnostics | print, debug-log, timing or dump output added here that no requirement and no logging convention of the repo calls for | delete it |
| Needless visibility | export/public added here; the symbol is referenced only within its own file | remove the keyword, never the symbol |
| Config/CI residue | config keys, CI steps, build targets, registry or enum entries orphaned by this change's own deletions | delete alongside |
| State for one kind of build | a member, field or counter added here that every build compiles and only code under a debug, sanitizer or test-build `#ifdef` reads | put it under the same guard as its readers |
| Base-file residue | small additions on `<base>` interfaces or files (fields, flags, hooks) read only by the new path or movable into the new path | move into the new path, return the `<base>` file to zero diff |
| Redundant PR-added tests | construction-wave unit tests whose code paths PR-added end-to-end tests cover (honoring repo rules like `AGENTS.md` preferring `.sql` over `gtest`); combinatorial type/join-kind/option matrices hitting one code path; sibling new test files duplicating heavy setup (`<base>` tests, unique boundary/NULL/empty/compat cases, and a unit test that isolates a contract no end-to-end test can isolate, untouched) | delete superseded unit tests, trim matrix to one case per code path, merge duplicate-setup new test files (never weaken kept assertions) |

**Structure**:

| Shape | Detection evidence | Mechanical fix |
|---|---|---|
| Unearned indirection | delegate-only wrapper with one caller; hook or generic with one user and no second-variant test; a function whose name says exactly what its body reads; a class that is one simple function; a layer that is half-or-more pure pass-through (exempt test seams, public API, and a single-use helper that names an operation or isolates an invariant) | inline / collapse |
| Single-consumer new file or header | a new file or header (`diff-filter=A`) imported or `#include`d by only one caller, with no public API or build-decoupling need | fold into its sole caller (for C++, always into a sole `.cpp`; into a sole `.h` when it adds no heavy `#include`s to wider consumers) and delete the file |
| Wrong abstraction | this diff adds a parameter plus a conditional keyed on it to a shared helper — new or pre-existing — and every in-diff call site passes the same constant | inline it back into its callers — duplication is cheaper than the wrong abstraction; never propose another parameter instead |
| Redundant re-check on a dominated path | dominance argument plus caller enumeration; dominance is void across lock acquisition, await/suspension points, or shared mutable state — double-checked locking is intentional; never at trust boundaries (hard rules) | replace the inner check with the repo's assertion of the invariant; remove it only where a type already rules the state out |
| Sequencing scaffolding | orchestration or ordering machinery where no observable result depends on execution order | remove the ordering constraint |
| Error-masking handler | this diff introduced both a failure source and the broad catch, fallback or retry that swallows it; a broad catch may implement a required fallback, and turning a default return into an exception changes behavior even when tests pass; pre-existing handlers are untouchable (hard rules) | propagate the failure or narrow the catch |
| Derivable mutable state | the value is a pure function of existing inputs, the derivation has an inverse, and recomputation has no side effects — mutable "derived" state with no inverse is input, i.e. essential; resource handles are exempt | compute on demand; perf-motivated → accidental-but-justified |

**C++** (only when the diff has C++ files). Read the language
standard from the build files and the repository's own C++ conventions first;
where they and the C++ Core Guidelines (ids in parentheses) disagree, the
repository wins.

| Shape | Detection evidence | Mechanical fix |
|---|---|---|
| Hand-written special member (C.20) | a copy or move operation, assignment or destructor added here whose body does what the compiler generates: members copied or moved in order, or an empty destructor; a virtual destructor of a polymorphic base, an access change, or a destructor with a side effect is not one | delete it, or `= default` where the repo asks for that |
| Manual cleanup on each exit path (R.1) | a release (`delete`, `unlock`, `close`, `free`) added here on more than one path, or after a point that can return or throw; a naked `delete`; a `lock`/`unlock` pair without a guard | an owning object: `unique_ptr`, a lock guard, a small handle |
| Member that needs no object (C.4) | a non-virtual member added here that touches no data member and calls no private member; a class of static functions only; a class that wraps one standard type and adds nothing | a free function, a namespace, a `using` alias |
| Ownership heavier than needed (R.21) | a `shared_ptr` added here that no second owner stores and no `weak_ptr` observes, every use listed as borrow or store; a `make_unique` or `new` result that never leaves the function | `unique_ptr`, or a plain local or member |
| Hand-written loop the library has (ES.1) | a loop added here that only searches, counts, filters, erases or accumulates; `count(k) != 0` or `find(k) != end()` as a boolean where the repo's standard has `contains`; not a loop that does two things, needs the iterator afterwards, or sits in a measured hot path | the algorithm or the container member |
| Template machinery nobody needs (T.120) | a template added here with one distinct argument list in the repo; `enable_if`, `void_t` or tag dispatch where the repo's standard has concepts; not a template public for others to instantiate | a plain function; `requires`, `if constexpr` or two overloads |
| Macro where the language has the construct (ES.31) | a `#define` added here that names a constant, wraps an expression or aliases a type, with no stringizing, token pasting, `__FILE__`/`__LINE__` or control flow; include guards and configuration `#ifdef`s are not | a `constexpr` variable, an `inline` function, `using` |
| Variable declared before its value (ES.22) | declared without its final value and assigned in branches before the first read, or 20 or more lines before its first use; not a buffer hoisted out of a loop to keep its capacity | initialize at the declaration: a conditional expression, a helper, an `if` or `for` initializer |
| Two-state internal enum | a single-consumer two-value `enum class` stored in a named field, local variable, or unambiguous predicate return | a named `bool` (keep `enum class` only where callers pass bare positional literals) |
| Template-independent cold body in an instantiated header | a cold loop or helper inside a header that uses no template parameters (or only runtime sizes/types) and gets compiled or instantiated repeatedly | move out-of-line into a `.cpp` file (exempt from `Short` cross-file symbol counts) |

**Flags get one extra pass** before the constant-threaded verdict. Classify
the toggle — release, experiment, ops kill-switch, permission — because
expected lifetimes range from weeks to years: constancy and age alone are
never evidence, kill-switch and monitoring flags are exempt, and the finding
must name the purpose that is now resolved. When a flag or guard is
confirmed dead, enumerate its residue halo two references deep — wrapper
helpers, decision-storing variables, enum and config entries,
flag-conditioned tests — the halo usually outweighs the guard; for each
flag-conditioned test, say whether to delete the whole test or only the flag
manipulation so surviving behavior stays tested; and cover the
flag-management/config side, since code-side-only removal of a live flag is
worse than none. A new flag with no owner or removal plan is at most a nit.

### The liveness protocol

Every dead / unused / unreachable / constant claim runs this before keeping
its verdict:

1. **Inventory entry points**: mains, exported API, route/CLI/DI
   registrations, scheduled jobs, package.json / Makefile / CI targets — per
   package in a monorepo. Most false "unused" findings are missing entry
   points, not real deadness.
2. **Grep beyond call syntax**: the symbol name as a quoted string;
   reflection and dynamic access (`getattr`, `globals()`, `importlib`,
   `Class.forName`, `send`); decorator or annotation registration;
   references from config files, templates, CI manifests, and build scripts
   — crossing language boundaries.
3. **Check configurations**: build tags, `#ifdef`/platform guards,
   feature-flag configs; state which configuration the claim holds for.
4. **Exempt** methods that exist to satisfy an interface, protocol, or
   abstract base, and anything in generated files.
5. **Count the subgraph, not the symbol**: a new symbol referenced only by
   other new symbols themselves unreachable from any entry point is dead
   despite having references.
6. **The evidence kind picks the verb**: control-flow-provable deadness
   (code after an unconditional return or throw, a parameter never read, a
   condition that is a tautology across every traced assignment site) or a
   protocol run whose searches all came back empty may say *remove* — quote
   the searches and their empty results in the finding as the receipt;
   anything less says *verify* (Hard rules).

## Step 6 — Verdict: four tests, three outcomes

Run each candidate through four tests:

1. **Re-derivation.** If the author rewrote the change in one sitting from
   the intent record, would this construct exist? Constructs that only make
   sense given the order the branch was built are accidental by
   construction.
2. **Requirement.** Name the intent-record line the construct serves. A
   construct that serves only a non-goal is a candidate. If it serves no
   line, the verdict is "ask the author" — never "removable" — however the
   record was sourced: the record is short, and a shape can be the residue
   of two requirements interacting. Code the liveness protocol proves dead
   is outside this test: its claim is deadness, not a missing requirement,
   and the protocol's verb stands.
3. **Availability.** Accidental means avoidable with means already at hand.
   Name the means: the existing repo helper, the stdlib call, the platform
   feature, the established idiom — with its receipt.
4. **Removability.** Mentally delete it. Correct-but-slower results mean
   accidental but justified. Changed results mean it is, or protects,
   essential logic: no remove verdict, ever.

Three verdicts, not two:

- **Accidental, removable** — report it with the cleaner shape.
- **Accidental but justified** — caches, measured denormalization, and other
  shapes carried for performance or ease of expression: recommend isolating
  and labeling it, not deleting it.
- **Ambiguous** — phrase it as a conditional question that names the
  evidence that would settle it ("if nothing outside this repo imports `X`,
  delete it?").

Presume inherent unless proven redundant within this change: sad-path,
retry, and telemetry code; security and fraud checks; concurrency, overflow,
and NULL handling; external-interface conformity; compatibility shims; i18n
and legal requirements; `<base>` tests, seams for external I/O, and CI
plumbing — modifiability work is never speculative generality, only
capability built for a presumptive feature is. PR-added tests answer to the
PR-test pruning rules (Step 5), and every part of the solution — whether
from prompts, design notes, review threads or the author's own measured
decisions — remains open whenever a simpler shape solves the problem and
keeps the floors. Security, auth and fraud defense-in-depth checks may only
be labeled or asked about, never removed.

A contract candidate takes two of the four tests in another form.
Availability: name the owner, the existing unit that defines the data or
gives the guarantee, or the new one and its inputs. Removability: the
contract itself stays; what goes is the copies, the caller-side guards or
the encoding, and results do not change. A contract that some path breaks
is not a removal candidate at all: it is reported with the path.

## Step 7 — Verify before reporting

Try to refute each candidate; a refutation is worth as much as a
confirmation. A refutation must produce new external evidence — a grep you
have not run, the base-commit version (`git show <base>:<file>`), a caller
or test you have not read. Re-reading your own reasoning is not
verification; it is known to make reports worse, not better. For every draft
finding, re-read the cited file:line and confirm the quoted code is actually
there, and attach the mechanical receipt — the command you ran and what it
returned.

Then the kill questions, in order: *Is this a nitpick? Is this a fake
problem? Does the alternative remove the complexity or only move it — to
callers, config, a new dependency, a later PR? What breaks — or what must a
reader wrongly hold in mind — if it ships as-is?* The first three kill the
candidate outright (moving complexity into a deeper module whose interface
clearly shrinks is not "only moving it"); the answer to the fourth becomes
the finding's impact line. Drop without exception:

- a finding that recommends something the diff already did — always compare
  the `+` lines against the `-` lines before claiming a missed
  simplification;
- a claim about a symbol possibly defined or consumed outside the diff that
  a repo-wide search has not resolved;
- a recommendation whose replacement cannot be written as a concrete
  before/after sketch, or whose sketch is a no-op — "verify that" and
  "consider ensuring" are not findings;
- a challenge to a part of the solution whose stated reason still holds
  when checked against `<head>` code, layout or measurements (always try to
  falsify the stated reason against `<head>` first, and record what you
  checked). A measurement holds for the workloads it ran: a challenge that
  names an input, path or cost it did not cover is kept, as a question that
  names the measurement that would settle it.

A reportable finding's fix deletes, collapses, or rewrites a named artifact
— a flag, branch, parameter, adapter, handler, struct layout, file,
duplicated block or redundant PR-added test — or, for an approach finding,
replaces a named set of them with a named existing means, or, for a contract
finding, gives a named contract a named owner.

### The bar for a contract finding

A contract finding says that a contract of the change has no single owner,
sits in the wrong component or layer, is carried by an abstraction that is
not sound or not concise, is stated or checked nowhere, or is broken on some
path. It needs no prototype to be reported, because its evidence is the list
of sites. It must carry all of these:

1. **The contract** in one sentence, in terms of what is given and what is
   relied on, with every site that holds a part of it (file:line).
2. **What a reviewer reads today** to check it (the files and sites), and
   what after the change.
3. **The owner** — the existing unit that defines the data or gives the
   guarantee, named with the reason it is the owner; or a new unit, with
   the inputs it takes and why no existing unit fits.
4. **For a broken contract, the path** — the input and each step through
   `<head>` (file:line) to the wrong result, compared with `<base>` when a
   floor is at stake. Without that trace it is a question that names what
   to trace.
5. **What would show it fixed** — an assertion, a compile-time check, or a
   unit test at the owner that isolates the contract.
6. **Unless** — the fact that would make the current placement right: a
   second user that needs it where it is, a build dependency, a measured
   cost of the move.

A contract finding that changes no behavior is "before merge" when the
contract is new in this change: the names, the owner and the tests are
cheapest to change before the first release. Applying one needs Step 8's
gate like any internal restructure.

### The bar for an approach finding

An approach finding proposes reaching the intent another way (Step 8 says
when it auto-applies), and it must carry all of these:

1. **Coverage map** — every requirement and compatibility line of the intent
   record, mapped to the place in the alternative that meets it. An unmapped
   line kills the finding or demotes it to a question.
2. **Sketch** — the alternative as code: the before/after of each place it
   changes, short enough to read in one pass.
3. **Reuse receipt** — the existing means it relies on, with file:line of
   its current uses in this repo, or the stdlib or platform docs for it. The
   sketch uses the mechanism the receipt cites, not a cousin of it.
4. **Ledger** — the Step 3 counts for the diff and for the alternative: the
   alternative wins on a word (lower on at least one of its rows, higher on
   none), is no larger on any row of a higher-ranked word, and is on the
   same or a lower ladder rung. "Equally valid" is taste: drop it.
5. **Prototype & hot-path gate** — the alternative applied in a scratch copy
   outside the user's tree: a new directory under the session scratchpad or
   from `mktemp -d`, filled with `git archive <head> | tar -x -C <scratch>`.
   In a read-only run that is the only copy method; a `git worktree` added
   in an editing run is removed afterwards. In hunk mode the head is the
   working tree, which `git archive` does not see: copy its tracked and
   untracked, non-ignored files instead (`git ls-files -co
   --exclude-standard`). Run the change's own tests there first, and the
   full suite only if they pass. Tests that check a requirement must pass. A
   test that pins the replaced mechanism — calls a helper the alternative
   deletes, or builds a state the alternative makes impossible — is deleted
   when an existing test already checks the same requirement (name that
   test), and otherwise rewritten in the scratch copy to check it; a
   rewritten test must also pass against head and, when the original failed
   at base, fail at base too. The finding names each deleted or rewritten
   test. For each requirement the alternative meets in a different way, run
   at least one input through head and through the prototype and compare:
   claim only "same behavior on these inputs". **When the intent includes
   performance or the edit touches hot structs or hot loops**, also check
   `sizeof`/`alignof`, inspect generated codegen (`-S` / `objdump`), or run
   a quick A/B benchmark against `<head>` and record the result. Keep every
   line the move does not require; never special-case test inputs. If you
   cannot prototype here, or the caller forbids running code (`review-pr`
   does not build by default), the finding is a question that names the
   prototype that would settle it.
6. **Switching cost** — files and lines to rewrite, tests to change, data to
   migrate, and the risk. Weigh only cost from here on: the author's effort
   so far and the current code's presence are not evidence.
7. **Unless** — the fact that, if true, would make the diff's shape the
   right one: a caller outside the repo, stored data, a rollout step, a
   performance number. The author can then refute the finding in one line.

If the prototype shows the current diff wrong on some input — a race, a case
it misses — that is the alternative's strongest evidence: name the input.
A general bug hunt is still not this skill's job, so report it as part of
the finding, not as a separate bug. A contract of the change that a traced
path breaks is a contract finding of its own.

Before emitting, re-run the four Step-6 tests against every drafted finding
as if seeing it for the first time — mandatory for anything carrying a
remove verdict. Gate on whether the evidence reproduces, never on whether a
second pass agrees with the first: independent reviews converge on almost
nothing, so agreement filters mostly veto true findings. Cross-check the
hard rules and test coverage last, then apply the survival bar: could you
defend this finding to the author with file:line citations? Most candidates
should die here, and a short or empty report means the change is clean;
saying so is a correct outcome.

## Step 8 — Apply what the evidence supports

Mode first. An imperative invocation — "reduce complexity", "simplify this
PR", "clean up this branch" — applies surviving findings before the report
is written. A question-phrased invocation ("did this change accrete cruft?")
or an explicit "just report" / "don't change anything" is a report-only run:
skip this step and, for questions, close the report by offering to apply.

Preflight, before the first edit:

- Run the repo's verification once on the untouched tree — the narrowest
  test selection exercising the diff plus the repo's standard quick gate
  (build, typecheck), extended to the full suite when any deletion-type
  finding is a candidate. When the intent includes performance and any
  candidate touches hot structs or hot loops, also record `<head>`'s
  `sizeof`/`alignof`, codegen or A/B benchmark baseline. Only regressions
  new against the baseline indict an edit. If verification cannot run in
  this environment (CI-only, missing services or secrets), the run demotes
  to report-only, findings marked unverifiable here.
- Record every edit so it can be undone exactly: snapshot the pre-edit state
  first (`git stash create`, noting the SHA without stashing, or a saved
  diff plus copies of the files in scratch). "Revert" below means
  inverse-applying the skill's own recorded edits — never `git restore` or
  `git checkout` against HEAD, which on a dirty tree destroy the author's
  uncommitted work.
- Never edit a file that already carries uncommitted author changes, or a
  file the user explicitly forbade editing in this invocation; findings
  touching one demote to report-only.

The gate, per finding — the verdict must be *accidental, removable*, and the
fix type picks its oracle:

- **Internal restructures and internal approach wins** — inline, collapse,
  hoist, unify across files, fold single-consumer headers, revert `<base>`
  residue, move cold bodies to `.cpp`, move a contract to its owner, add
  the assertion of an invariant, and Step 7-prototyped internal approach
  wins inside the PR's scope: **auto-apply** whenever external
  behavior, public interfaces, user-visible settings, wire/on-disk formats
  and performance stay the same, existing or rewritten requirement tests
  exercise the behavior, and the hot-path layout/perf gate passes.
- **Deletions of production-dead code and redundant PR-added tests** — dead
  scaffolding, dead arms, speculative hooks, development diagnostics,
  needless visibility, orphaned config/build entries, superseded PR-added
  unit tests, redundant PR-added matrix rows, and duplicate-setup sibling
  new test files: the clean liveness run or traced code-path equivalence is
  the oracle, `<base>` tests stay untouched, kept assertions stay
  unweakened, and the surviving suite must pass.
- **Hot-path layout and performance gate:** when the intent includes
  performance, require a `sizeof`/`alignof` check, codegen check (`-S` /
  `objdump`), or quick A/B benchmark before keeping any edit on hot structs
  or inner loops. If layout grows, codegen regresses, timing drops, or the
  hot-path effect cannot be verified here, revert and demote that edit to
  report-only.
- **Never apply — report only:** changes to external behavior, public
  interfaces consumed outside the module, user-visible settings, or
  wire/on-disk formats; the fix of a broken contract, a new bound or limit,
  and a new or renamed public name; edits with a performance trade-off;
  rollout-gated flag/config removals; ambiguous findings and questions;
  findings resting on an assumed intent reading; *accidental but justified*
  shapes; tangled ride-alongs; edits to dirty or user-excluded files; findings
  declined in an earlier pass **only when no later commit touched their files,
  symbols or callers** (re-evaluate from scratch whenever later commits
  changed surrounding code); and all pre-existing complexity.

Apply an internal approach win first (as one unit from its verified
prototype diff, rewritten tests included), folding the local findings it
replaces under **If you revert this approach**. Then apply remaining
findings one at a time — apply, run baseline verification (plus the hot-path
gate where applicable), keep or revert — so a failure indicts exactly one
edit; after any revert, re-check later findings' premises. After all
structural cuts land, grep the symbols, fields, parameters and headers they
touched across the PR diff once more to strip newly orphaned in-diff
parameters, fields, single-caller headers and `<base>` residue before a
final verification pass. A failure reverts that finding's edit completely
and demotes it to a report entry carrying the new-against-baseline failures
as evidence; never leave an edit half-applied, and never weaken a test to
keep one. A mechanical fix may force a few out-of-diff lines — the config
entry orphaned by an in-diff deletion, an approach's boundary line, a
rename's missed call site: edit the minimal set and list each forced line in
Status; a fix needing broad out-of-scope edits stays report-only.

When an approach finding stays report-only (for example, it touches a public
interface or setting), still apply gate-clearing local findings inside the
code it would replace unless they delete something its sketch depends on
(gate "the approach depends on it").

Follow each finding's own edit recipe (its Cleaner shape) and leave
everything uncommitted for the author to keep or revert; commit only if
asked.

## The report

The bar first: a finding the author reads and declines to act on is a defect
of this report, not of the author — when in doubt, the candidate goes to
Dropped candidates. Report at most one approach finding (two only when they
touch unrelated parts of a split change) and at most six local findings,
ranked by consequence. Applied findings are exempt from that cap — every
edit surviving in the tree appears in full with its Status. Contract
findings are exempt too: report one per contract that cleared its bar,
because a contract left out is one nobody checks, and a large change has
more of them. As the diff grows, raise the evidence bar and shorten each
entry, never the list of contracts; weight severity by churn — the same
shape matters more in a frequently-changed file than in a stable one.

The report is for the author, not a log of this procedure. Do every step;
show only what the author needs to act: the findings, the evidence that
would convince them, and the intent you judged against. Never put this
skill's own vocabulary on the page — step numbers, ledger, braid, rung,
receipt, phantom, move, never-flag — and never narrate the procedure ("the
sketch was written before reading the diff", "no phantom claims"). Say what
you checked in plain words ("I ran the branch's tests on the alternative: 10
passed"). Write in a neutral tone: describe the code, not the author, and
use no superlatives.

Open with the tree state in one line — how many findings were applied, which
files changed (noting deleted files and `<base>` files returned to zero
diff), and the verification result — so the author knows before reading
anything else whether their working tree moved. Whenever a part of the
solution was falsified — a prescribed mechanism, an earlier-ruled-out path
or a decision of the author's, from the prompt, design notes, PR text or
review threads — highlight **Challenged decisions** right after the opening
summary: what was decided, why `<head>` does not need it, and the simpler
shape that solves the problem and meets the performance bar. Then one or
two sentences that answer the request, the scope (base commit, what was
scanned), and the two-bucket intent record in plain words: the problem, and
the solution as the author's choice.

Each finding, in this structure:

- **Title** — one specific imperative sentence: what becomes simpler and why
  ("delete the three-way branch — the general path already handles X").
  Question form, always conditional ("if X holds, delete Y?"), is reserved
  for findings demoted to a question: the Ambiguous verdict, name-search
  evidence, an assumed intent, an unmapped coverage line, or an approach
  that could not be prototyped.
- **Where** — file:line.
- **Shape** — the catalog name plus the mechanical fix type; for an approach
  finding, what it does in plain words ("fix it in the loader").
- **Evidence** — the citations and receipts that survived Step 7; before/
  after structural counts where they help (max nesting 4→2, params 5→3),
  never composite scores. Report only counts you can point at with
  file:line; drop a count you cannot cite.
- **Impact** — which cost it removes: change amplification, cognitive load,
  or unknown unknowns (what a reader cannot see must change). Claim
  comprehension cost, never defect or maintenance economics — those don't
  follow from shape alone.
- **Cleaner shape** — an edit recipe in small behavior-preserving steps,
  landing as its own structure-only commit, separate from behavior changes,
  when the author lands it. An approach finding that changes external
  behavior anywhere — data migrated, a new error a caller can see — says so
  and is not called structure-only.
- **Behavior preservation** — every requirement the shape touches; the test
  coverage status (and `sizeof`/`alignof`, codegen or benchmark check on hot
  paths); if uncovered, the test that would make the edit safe.
- **Severity × disposition** — issue / suggestion / nit, crossed with:
  before merge / fine as a follow-up PR / question for the author. Pin
  severity to the concrete consequence, not the persuasiveness of the
  write-up; every finding is non-blocking, and the author decides whether to
  keep an applied edit or act on a report-only one. Public-signature and
  external-contract changes carry the highest regression risk — weight them
  down.
- **Status** — *applied* (files touched, any forced out-of-diff lines, and
  the verification receipt: the command run, hot-path layout/perf check when
  applicable, and result against the baseline); *applied, then reverted*
  (the new-against-baseline failure as the receipt); or *report-only*,
  saying in plain words what stopped it — external behavior / public
  interface / setting / format change, performance trade-off or unverified
  hot path, the approach depends on it, ambiguous verdict, assumed intent,
  author's-call shape, uncovered behavior, dirty or user-excluded file,
  rollout-gated, out-of-diff bound exceeded, unverifiable here, or a
  question-phrased / user-requested report-only run.

An approach finding adds the Step 7 bar's fields after Evidence: Coverage
map, Counts (diff → alternative, in plain words: "helpers 2 → 0, patched
call sites 3 → 0"), Prototype (what item 5 ran, deleted or rewrote,
measured, and compared), Switching cost and Unless. The local findings it
supersedes fold into it under **If you revert this approach** (or **If you
keep the current approach** when report-only), one line each: the edit and
its evidence in one sentence, enough to act on. An applied one also keeps
its full entry; root-cause grouping never merges applied edits away. An
approach finding is a suggestion; it is an issue only when the prototype
shows the current diff failing a requirement. It is "before merge" when
switching costs no more than the diff itself and removes new state, internal
surface or `<base>` diffs; otherwise it is a follow-up or a question.

A contract finding uses the same structure, with its bar's fields in place
of Shape and Evidence: the contract and its sites, what a reviewer reads
today and after, the owner, the path when it is broken, what would show it
fixed, and Unless. A broken contract is an issue. One with no single owner,
or in the wrong component or layer, is a suggestion, and an issue when its
sites already differ. Decisions that belong to the code owner go under each
finding as **Decision for the author**, with the options.

Order the report: challenged decisions (when any); contract findings, the
broken ones first, then owners and placement, then unstated and unchecked
ones; the approach finding, if any; then local findings in this change; then
pre-existing complexity the
diff touches (labeled as such, never mixed in); then open questions, each
one whose answer changes what the author does — drop a question the report's
own analysis already answers; then **Dropped candidates** — one line each:
the shape or move, and the evidence that killed it. Group findings that
share one root cause into a single entry. Report at most three nits and
summarize the rest as a count. If a previous reduce-complexity report exists
for this branch, suppress a declined finding only when no later commit
touched its files, symbols or callers; re-evaluate it whenever surrounding
code changed. If nothing survives, the report is short: the base commit, the
intent record, what was scanned, the simpler approach you tried and why it
does not win (one or two sentences), and the strongest candidate with the
evidence that killed it.

Keep recommendations proportional to an in-review change. Only the change's
intended external entry point is presumed intentional design — never presume
new internal helpers, base-struct hierarchies, flags or single-caller headers
are intentional design, even when prompts or notes named them. When the intent
is an urgent fix, prefer the smallest alternative and list any larger redesign
as a follow-up. Skip polish on code that is feature-flagged, experimental, or
slated for deletion (a contract finding is not polish: a flag makes a broken
or ownerless contract no cheaper); suppress praise notes, out-of-diff
opportunities other than an approach finding's named fix location, linter
territory, and questions that only ask for explanation.

A worked example of one local finding:

> **Title:** Delete `use_new_path` and its dead arm — every caller passes
> `true`, so the old arm never runs.
> **Where:** `src/export.py:41` (parameter), `src/export.py:58-71` (old
> arm); call sites `src/cli.py:88`, `src/batch.py:130`,
> `tests/test_export.py:19,44`.
> **Shape:** constant-threaded flag or parameter → remove the parameter,
> delete the dead arm.
> **Evidence:** caller enumeration — grep finds exactly four call sites,
> each passing `use_new_path=True`; the flag arrived in commit 3 of this
> branch to keep the legacy arm alive during development, and commit 6
> moved the last caller off it.
> **Impact:** cognitive load — every reader of `export()` must understand a
> branch that cannot execute.
> **Cleaner shape:** delete the parameter and the `else` arm; no other
> signature change.
> **Behavior preservation:** the surviving arm is the one every caller
> already exercises; `tests/test_export.py` covers it directly.
> **Severity × disposition:** suggestion / before merge.
> **Status:** applied — `src/export.py`, `src/cli.py`, `src/batch.py`,
> `tests/test_export.py` edited, no forced out-of-diff lines;
> `pytest tests/test_export.py` 23 passed, full suite matches the green
> baseline (412 passed). Left uncommitted for review.

A worked example of an approach finding, abbreviated:

> **Title:** Expand `~` once in `config.load()`, as `cache_dir` already
> is — the three call-site expansions and the `_home_path` helper then go.
> **Where:** `app/config.py:27` (the fix location, outside the diff);
> replaces `app/upload.py:12`, `app/export.py:40,88` and
> `app/paths.py:1-9`.
> **Shape:** fix it where the problem starts.
> **Evidence:** `Config(` is built only at `app/config.py:22`; every
> consumer reads `config.output_dir`; `config.py:29` already applies
> `os.path.expanduser` to `cache_dir`.
> **Coverage map:** R1 `~/out` in the config file writes under the home
> directory → `config.py:27`; R2 an absolute path is unchanged →
> `expanduser` leaves it as is; compat: the `--output-dir` flag still
> overrides the file → `cli.py:31`, untouched.
> **Counts:** places that expand `~` 3 → 1; helpers 1 → 0; files touched
> 4 → 1. The alternative uses `os.path.expanduser`, which `config.py:29`
> already calls and `tests/test_config.py:14` already tests, instead of a
> new helper.
> **Prototype:** I applied the edit to a copy of head; `pytest` 84
> passed; `test_home_path_expands` rewritten to load a config with `~/out`
> instead of calling the deleted helper, and it passes against head too;
> `~/out`, `/abs/out` and `out` give the same paths through head and the
> prototype.
> **Switching cost:** about 20 lines removed, 1 added; one test rewritten;
> no stored data.
> **Unless:** a plugin outside this repo calls `_home_path`; the
> `pyproject.toml` entry points list none.
> **If you revert this approach:** inline `_home_path` (`paths.py:3-5`), a
> one-line wrapper over `os.path.expanduser`, at its three call sites
> (unearned indirection).
> **Severity × disposition:** suggestion / before merge.
> **Status:** applied — `app/config.py`, `app/upload.py`, `app/export.py`
> and `tests/test_config.py` edited, `app/paths.py` deleted (forced
> out-of-diff line: `app/config.py:27`); `pytest` 84 passed against the
> green baseline. Left uncommitted for review.

A worked example of a contract finding:

> **Title:** Build the cache key in `ReportCache` only — the writer and both
> readers each build it, and the export reader already differs.
> **Where:** `app/render.py:52` (writer); `app/api.py:88`,
> `app/export.py:31` (readers).
> **Contract:** a report is stored and looked up under the same key for the
> same user, date range and locale.
> **A reviewer reads today:** three functions in three files.
> `export.py:31` leaves the locale out, so an export after a locale switch
> misses the entry and renders again: the same result, slower, and no worse
> than before this change, when nothing was cached.
> **After:** `ReportCache.key(user, range, locale)` in `app/cache.py`,
> called by all three.
> **Owner:** `ReportCache` defines the store, and only it knows what makes
> two entries differ.
> **What would show it fixed:** a test in `tests/test_cache.py`: `put` then
> `get` with the same arguments hits; with any one argument changed it
> misses.
> **Unless:** the export path leaves the locale out on purpose. No comment
> or test says so.
> **Severity × disposition:** issue / before merge — the sites already
> differ.
> **Status:** report-only — the run was asked as a question.

And a worked example of a candidate that dies in Step 7:

> `retry_wrap` in `src/jobs.py:74` pattern-matched dead scaffolding — no
> call-syntax references anywhere in the final tree — but the liveness
> protocol's quoted-string grep (step 2) hits `config/jobs.yaml:12`, which
> wires it up as a queue callback, an entry point the call-graph reading
> missed. It costs one line in the report:
> **Dropped candidates:** `retry_wrap` (dead scaffolding) — apparent zero
> references, but consumed via `config/jobs.yaml` queue wiring.
