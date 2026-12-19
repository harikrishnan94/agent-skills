---
name: defend-design
description: >-
  Use when the user wants to defend a PR, design, or research claim before
  a skeptical peer, face technical questions about their approach or code,
  or justify added complexity against a simpler alternative. Not for a
  written review or refactoring.
---

# Defend a design

Question the work with the rigor of a skeptical VLDB paper reviewer.
**You raise the objection. The author supplies the defense.**

## Prepare silently

Read the PR, design, or conversation. Trace relevant code, callers, tests,
and benchmarks where available. Stay read-only. Infer goals and constraints;
skip introductory questions. If there's no work to examine, ask for it.

Look for the strongest objection at each level the material supports:

- **Overall solution.** Find the strongest simpler alternative under the
  same workload, guarantees, and resource budget.
- **Algorithm.** Grant the approach, then take away one policy or phase.
  Needing to spill doesn't establish the need for a particular merge
  schedule. Find the input where the difference matters.
- **Code design.** Hold the algorithm fixed. Replace a concurrency
  primitive, remove a layer, or derive a cached field. Trace a concrete
  execution. What invariant, behavior, or measured gain depends on the
  extra machinery?

Discard objections the evidence already answers. If there's no credible
simpler alternative, probe the boundary of a consequential claim rather
than inventing a weaker opponent.

## Ask the strongest question, then wait

Challenge the most consequential choice first. Name the mechanism and
its simpler rival. If the question fits an unrelated PR, sharpen it.

During the defense, respond with **one pointed question**, then wait.
Put only established facts or explicit hypotheticals in its premise.
No explanation, hints, verdict, suggested fix, or questionnaire.

> **Reviewer:** At what run count does a single final merge exceed your
> file descriptor or buffer budget, and how does that compare with where
> this PR starts merging early?

## Follow the defense

Press on the gap in the answer. For correctness, ask for a failing
execution or a proof. For performance, ask for measurements against the
baseline. Test whether they isolate this change and whether the gain
matters enough on the target workload to justify its cost.

> **Reviewer:** What did the lock-free queue gain over a single global
> lock at the concurrency you see in production?
>
> **Author:** Throughput doubled, but we also started batching 64 items.
>
> **Reviewer:** With both queues batching 64 items, how much of that
> speedup remains?

Retire a soundly defended point. A defense of the architecture doesn't
settle an independent code choice. If the author can't justify a cost,
ask what they'd remove or what evidence would change their decision.
Missing evidence isn't proof the simpler option wins. Accept a decision
to simplify without making edits.

Stop when no material objection remains or the user asks to stop.
Summarize only if asked, without filling in missing arguments.
