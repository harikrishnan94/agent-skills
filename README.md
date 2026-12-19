# agent-skills

Portable `SKILL.md` capability packs and hooks for AI coding agents — written once and shared across **Claude Code, Codex, Cursor, and GitHub Copilot**.

A skill is a small Markdown file with YAML frontmatter (`name` + `description`) that an agent loads on demand when a task matches its description. Because the format is shared, the same skill drops into each agent's skills directory unchanged. Hooks add agent-specific automation (e.g. session memory) on top.

## Skills

| Skill | What it does |
| --- | --- |
| [`spec`](skills/spec/SKILL.md) | Generate a persistent specification — the *what* and *why* of a change — with no open decisions in its scope. The spec is the durable artifact; code is a (re)generable output. |
| [`defend-design`](skills/defend-design/SKILL.md) | Defend a PR, design, or claim before a skeptical VLDB-style reviewer. It challenges approach, algorithm, code choices, benchmarks, and trade-offs against simpler alternatives, then summarizes what held up and what stays undefended. Read-only. |
| [`second-opinion`](skills/second-opinion/SKILL.md) | Prepare a self-contained brief to paste into a separate, independent model session for a peer review of a spec, plan, or implementation diff. Returns severity-labelled findings. |
| [`prompt-builder`](skills/prompt-builder/SKILL.md) | Turn a modular skeleton into a concrete, evidence-driven prompt for an unattended or interactive engineering task (pre-registration, ≥3 converging sources, adversarial review). |
| [`reduce-complexity`](skills/reduce-complexity/SKILL.md) | Fixes the problem a PR or feature branch solves and treats its solution as open: looks for a simpler, more boring way to solve the same problem, for contracts with no single owner or in the wrong component or layer, and for complexity left over while it was built. Owns code shape at every level (plus redundant PR-added tests), checks hot-path layout/performance when perf is in scope, and auto-applies proven internal simplifications and restructures when asked to simplify. Questions and explicit report-only requests review without editing. Leaves edits uncommitted unless asked to commit. |
| [`brain-dump`](skills/brain-dump/SKILL.md) | Generate a per-workstream Done / Handover note by scanning agent sessions across Cursor, Claude Code, Codex, and Copilot CLI in a time window. |
| [`humanize`](skills/humanize/SKILL.md) | Reduce unnecessary code, comment and redundant PR-test lines so reviewers can understand a change without the author's agent history. A comment stays only for a reason it states, so history, process and benchmark narration goes; each contract is stated once at the unit that gives it; names use one plain term per concept, user-visible names included; PR-added tests check one case per code path, a unit test that isolates a contract stays, and `<base>` tests stay untouched. Preserves behavior. Fixes an existing diff by default. Leaves code shape to `reduce-complexity`. |
| [`clean-change`](skills/clean-change/SKILL.md) | Runs `humanize` and `reduce-complexity` from a fresh non-authoring context over a change of several files, with parallel read-only subagents in two phases. Phase 1 records the contracts each group of files defines, relies on or changes. Phase 2 gives every contract to a fresh set of subagents, regrouped by contract where that fits better: each checks that its contracts are right, who owns them, and whether each abstraction is sound, concise and in the right component and layer, then judges every hunk with both skills. Only the problem the change solves is fixed; the solution is open to challenge. The main agent merges and applies edits once, sweeps second-order orphans, and writes one report. |
| [`clarify-intent-first`](skills/clarify-intent-first/SKILL.md) | Do read-only reconnaissance, then ask targeted clarifying questions before starting ambiguous or underspecified coding, debugging, refactoring, or investigation work. |
| [`plain-prose`](skills/plain-prose/SKILL.md) | Make prose a reader understands in one pass, non-native readers included: ten domain-neutral tests grounded in controlled-language standards and psycholinguistics — dependency distance, topic/stress position, an unfamiliar-term budget, no noun stacks, no private vocabulary. For commit messages, PR text and replies, Slack, mail, docs, and comments. Simplifies the sentence, never the content. |
| [`delegate-to-cursor`](skills/delegate-to-cursor/SKILL.md) | Offload the implementation typing of a settled plan to the Cursor CLI (`cursor-agent`) — reaching Grok, Gemini and GPT/Codex — while the calling agent keeps the planning and does the verification itself. Audits what the delegate actually did and flags claim/reality mismatches. |
| [`review-pr`](skills/review-pr/SKILL.md) | Review a PR the way Hari does, his own included (no greeting, `COMMENT` event): a self-contained visual explanation (problem, before/after, performance, correctness, interactions), a report-only `clean-change` pass (contracts first, then `reduce-complexity` and `humanize`, in parallel subagents per group of files) and a `plain-prose` pass, his evidence checks with an independent challenge, and a few short comments in his voice anchored to exact lines. The package has a fixed format that ends in a Review record with the result of every step (none skipped for budget), and `scripts/check_review.py` must pass on it before it is shown. Posts only after explicit approval. |
| [`notion-day-update`](skills/notion-day-update/SKILL.md) | Draft one day of Hari's Notion "This Week" log in the page's own format: outcomes per workstream within a point budget, verb-first, no commit SHAs or housekeeping, tables kept. Collects the day's work from `brain-dump` sessions on localhost and `ssh dev`, GitHub, Gmail, and Calendar, runs `plain-prose`, and writes to Notion only after he approves the exact text, with a targeted `update_content` that keeps his own edits. |
| [`watch-pr`](skills/watch-pr/SKILL.md) | Watch a PR across CI rounds, attribute failures, validate and push authorized fixes, and hand off between agents. Includes a read-only observer. Requires 🕵 attribution on every GitHub comment it posts, including review replies; the marker is not used in PR/issue titles or bodies, or commit messages. Its pre-commit quality passes depend on the `humanize`, `plain-prose` and `reduce-complexity` skills. |
| [`pr-description`](skills/pr-description/SKILL.md) | Write or update a PR title, description and changelog entry the way Hari wants them, top-down: what the PR does in at most three plain sentences, then the numbers (a screenshot of the CI report, or a table for runs outside CI), then `How it works:` with the idea of the change for the reviewer. Leaves out history, tests, a reading order and statements that nothing changes. Runs `hari-voice`, `humanize` and `plain-prose`, fact-checks against the pushed head, and `scripts/check_body.py` must pass on the draft before two fresh readers check it. Shows the draft and stops; posts only when asked. |

## Hooks

**agent-memory is off by default.** It was uninstalled from the mac and `dev` on 2026-11-10 to see how agents behave without it, and the installer refuses to run without `--enable`.

The **agent-memory** system ([`hooks/agent-memory/`](hooks/agent-memory/), design in [`docs/session-memory.md`](docs/session-memory.md)) gives all four agents a shared, durable working memory in one store (`~/.agent-memory`): a bounded, agent-neutral working-state checkpoint per session, a mechanical event journal maintained by hooks, cross-session and cross-agent resume (`adopt`), staleness enforcement at turn end, history search, and a `doctor` that validates each host's installation. It supersedes the earlier per-agent `session-scratchpad` hooks — the installer removes those automatically.

One Python core ([`agent_memory.py`](hooks/agent-memory/agent_memory.py)) handles all four agents; per-agent adapters are just symlinks plus each platform's native hook registration (from [`snippets/`](hooks/agent-memory/snippets/)):

| Agent | Events used | Post-compaction recovery | Notes |
| --- | --- | --- | --- |
| Claude Code | SessionStart, UserPromptSubmit, PostToolUse, Stop, PreCompact, SessionEnd | SessionStart re-fires with `source=compact` | strongest platform |
| Codex | SessionStart, UserPromptSubmit, PostToolUse, Stop, Pre/PostCompact | next user prompt re-injects | trust hooks once in the TUI or `codex exec` silently skips them |
| Cursor | sessionStart, beforeSubmitPrompt, postToolUse, stop, preCompact, sessionEnd | next tool call re-injects (also covers resume) | prompt/stop hooks don't fire in `-p` print mode |
| Copilot CLI | sessionStart, userPromptSubmitted, postToolUse, agentStop, preCompact, sessionEnd | next tool call re-injects | 10 KB injection cap; hook files load at CLI startup |

Install/upgrade on a host that has the repo cloned (idempotent):

```bash
hooks/install-multi-agent-hooks.sh --enable
python3 hooks/agent-memory/agent_memory.py doctor   # validate
```

Tests: `tests/run.sh`.

## Evals

[`evals/`](evals/) holds regression tests for `humanize`, `reduce-complexity` and `prompt-builder`: small fixture repositories with a known problem, and scripts that grade what an agent did with them. [`evals/README.md`](evals/README.md) says how to build a fixture, run a skill on it and grade the result. Run output goes to `evals/<skill>-workspace/`, which git ignores.

## Installing

Each agent loads skills from its own directory. Copy the skill folders in:

| Agent | Skills directory |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| Cursor | `~/.cursor/skills-cursor/` |
| Copilot CLI | `~/.copilot/skills/` |

```bash
SRC="$PWD/skills"
for dest in ~/.claude/skills ~/.codex/skills ~/.cursor/skills-cursor ~/.copilot/skills; do
  mkdir -p "$dest"
  rsync -a --exclude '.DS_Store' "$SRC"/ "$dest"/
done
```

`rsync` (without `--delete`) merges these skills in without disturbing any others already present. To stay in sync with the repo instead of copying, symlink each skill folder into the target directory.

## Conventions

- One skill per directory: `skills/<name>/SKILL.md`, plus any scripts the skill needs under `skills/<name>/scripts/`.
- Frontmatter is a `name` and a `description` that states **when** to use the skill — the agent matches tasks against it, so be specific about triggers.
- Set `disable-model-invocation: true` for skills that should only run when the user explicitly asks.
- Keep skills agent-agnostic where possible; isolate anything agent-specific in `hooks/`.
