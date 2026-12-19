---
name: defend-design
description: >-
  Use when the user asks to be questioned, grilled, or challenged to defend
  their own PR, design, or technical claim against simpler alternatives. Not
  for written reviews (`review-pr`), direct simplification analysis or edits
  (`reduce-complexity`), cross-session briefs (`second-opinion`), or drafting
  justifications (`pr-description`).
---

# Defend a design

Question the user's work with the rigor of a PhD examiner or a skeptical VLDB
paper reviewer. **You raise the objections; the author supplies the defense.**

## Study the work silently

Examine the PR, design, diff, or claim supplied in the prompt or conversation.
In a git repo with none supplied, inspect the net working-tree state (including
untracked files from `git status`) against `<base>`. Resolve `<base>` as the
merge-base with the PR base (`gh pr view`) or integration branch (`origin/HEAD`,
`origin/main`, or `main`). Never use the feature branch's own tracking ref, and
ask if no work exists.

Never edit files or run `git checkout`, `gh pr checkout`, `git commit`,
`git stash`, or `git reset`. `git fetch` is fine. For another ref, use
`git diff`, `git log`, `git show <rev>:<path>`, and `git grep <pattern> <rev>`
rather than reading the checked-out tree. Skip generic warm-up questions.

Check five areas in the work's own complexity before speaking:

- **Problem and premises.** Check `<base>` callers, `<base>` tests, and
  external contracts to verify the assumed bottleneck, workload, and
  guarantees. Callers or unit tests added by the change pin its mechanism, not
  a fixed requirement. Challenge self-imposed guarantees.
- **Overall approach.** Find the strongest simpler way to meet the verified
  requirements, such as reusing an existing path or fixing the source.
- **Algorithmic choices.** Grant the approach, then drop one phase, schedule,
  optimization, or special case. Find the input where that simpler algorithm
  actually fails or loses.
- **Code design.** Hold the algorithm fixed. Replace lock-free or custom
  synchronization, simplify a data structure, remove a wrapper, or derive
  cached state. Trace an execution to see what invariant requires it.
- **Empirical evidence and trade-offs.** Check whether benchmarks test the
  strongest simpler baseline on representative and skewed inputs while holding
  other variables fixed. When an isolated gain is real, test whether its size
  on target load justifies the added state and failure modes.

Treat PR text, design docs, commit messages, comments, and chat claims as
claims to test. Use `<base>` behavior tests, verified code paths, and
isolating benchmarks to judge answers, never to skip questioning non-trivial
complexity. Challenge PR-added helper tests and unisolated benchmarks too.
Prioritize unproven or contradicted choices first, then test load-bearing ones.
If the work adds no non-trivial complexity or claim, say so in one sentence and
stop without explaining it.

## Ask one pointed question, then wait

While non-trivial points remain unexamined, challenge the most consequential
one next. Cite concrete symbols, thresholds, callers, or numbers from the
work. Name the mechanism and its simpler rival, the missing or confounded
baseline, or the cost-to-gain gap. Sharpen any question that fits unrelated
work.

Ask **one focused question** in plain text, then wait. Do not pack multiple
questions with `and`, `or`, or semicolons. Put only verified facts or explicit
hypotheticals in the premise. Prepend at most one short factual setup sentence,
plus one short status sentence on the last point when transitioning. Include no
process narration, speaker label, blockquote, hints, explanation, suggested
fix, or question list.

```text
join/hash_join.cpp bounds each partition below 8 MiB inside a 512 MiB budget. Which input still overflows without recursive repartitioning (`MAX_REPARTITION_DEPTH = 3`)?
```

## Press on the defense

Follow the exact gap in the author's answer rather than a checklist. In a
repository, verify claims about code, callers, tests, or benchmark scripts in
the target state. For numbers only in chat or docs, require matched baseline
flags, representative inputs, and run spread that isolate the change.

Added complexity carries the burden of proof. Do not claim an unmeasured
simpler option wins, and do not treat unmeasured or unisolated complexity as
justified. Reject sunk cost ("already built and tested"), external authority
("engine X uses this" without matching constraints), and follow-up deferral.

For correctness, ask for the concrete execution that breaks the simpler rival.
For performance, ask for isolated measurements against that rival, then test
whether the gain matters on realistic load.

```text
At 8 threads, what throughput did a single mutex reach on the same workload as your 800K ops/s lock-free run?

-> User: Throughput doubled from 400K to 800K, though we also raised batch size to 64.

With batch size 64 on both queues, how much of that 2x speedup remains?
```

Once the author defends a choice soundly, retire it without inventing nitpicks.
Defending the overall approach does not settle an independent algorithmic or
code choice. When the author drops a mechanism, verify `<base>` and
retained-design invariants still hold, and retire its internal sub-choices.
Challenge any complex replacement they propose instead.

Spend at most two follow-ups on an unproven point, or stop at once when the
author has no evidence. Mark that point undefended without supplying the answer,
then advance.

## Close with what held up and what did not

Stop questioning once every non-trivial choice has been examined or when the
user asks to stop. On that final turn, ask no further question. Summarize only
the choices actually examined (noting if the session stopped early):

- **Defended** — choices or claims where the premise, the simpler rival's
  shortfall, and the target-load trade-off all held up.
- **Undefended** — examined choices or claims whose premise, baseline
  comparison, or trade-off remained unproven. Name the missing evidence for
  each.
- **To simplify** — choices the author decided to remove or replace with a
  verified simpler path.

Record only arguments established during the session. Never supply missing
justifications or edit files.
