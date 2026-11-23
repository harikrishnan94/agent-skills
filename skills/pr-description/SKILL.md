---
name: pr-description
description: >-
  Write or update a GitHub pull request title, description and changelog entry
  the way Hari wants them, top-down: a succinct statement of what the PR does,
  then its performance numbers, then a brief change description that helps the
  reviewer read the code. Use whenever asked to draft, write, rewrite, update,
  shorten, fix or fact-check a PR description, body, title or changelog entry,
  before `gh pr create`, and on "post update to PR N". Returns a draft in chat
  and stops; it posts only when Hari explicitly asks. Use it together with,
  and in preference to, a repository's generic PR description skill.
---

# Write a pull request description

A description is read top-down. The top says what the PR does, in a few
sentences that an engineer outside the subsystem can follow, and shows the
numbers. A reader who stops there has what they need. The end is for the
reviewer: a brief description of the change, to read before the code. No part
tells a story: not how master came to be this way, and not how the change
was built.

## Ground rules

- **Show and stop by default.** Put the draft in chat and end there. Post it
  to GitHub only when Hari explicitly asked for that, in his request or after
  he saw the draft. Push code only when he explicitly asked for a push: "post
  update to PR N" asks for an edit of the description, not for a push.
- **Describe the pushed head, as if the branch had always looked like this.**
  Check every sentence, name and number against the code at the head. If the
  draft would be false against what is pushed, say so and ask.
- **The repository decides the format**: its PR template, its changelog
  categories and its own PR description skill (ClickHouse:
  `.github/PULL_REQUEST_TEMPLATE.md` and `clickhouse-pr-description`). This
  skill decides the content and its order.
- **An update is the smallest edit.** Start from the live body. Keep its
  opening lines, paragraph order, diagrams and length. Change only what the
  code no longer matches. Keep bot blocks (CI links, version info) byte for
  byte. If the live body is not in the shape below, say so and offer to
  recast it. Recast only when asked.

## Title

- One line that says what the PR does. It starts with a verb ("Pack",
  "Hide", "Refuse"), or with "Faster" when speed is the point: "Faster
  `sipHash128` on `String` and `FixedString` columns".
- It names the thing that changes and the case it applies to: "Pack `String`
  join keys when the hash table outgrows the L2 cache". "Improve hash joins"
  names neither.
- It is written for the same reader as the top of the body: no term from
  inside the subsystem, and no name that the PR adds, unless adding it is
  the point of the PR.
- Code names in backticks. About 80 characters. No measured number, no issue
  or PR number, no period at the end, and no prefix such as `fix:` unless the
  repository asks for one.
- The first sentence of the body says the same thing with more detail. If
  the two disagree, one of them is wrong.
- Propose a title change apart from the body.

## Shape

A small change (a test fix, a revert, one function) gets 1-3 sentences on
what it does, then the template. No list, no diagram, no `How it works:` part.

Anything larger has three parts in this order, with no Markdown headings
above the template:

1. **What the PR does.** After the `Closes:` and `Related:` links (full URLs,
   one per line; in a stack, one line on what this PR sits on and what sits
   on it), at most 3 sentences of at most 25 words each. The first states the
   change by its effect, and does not open with "This PR". Write this part at
   a level that needs no definition: when a sentence needs one, its detail
   belongs under `How it works:`.
   When the title does not give the reason, one sentence adds it: what goes
   wrong without the change. Mention query results, settings, profile events
   or compatibility only when the PR changes them. Never say that something
   does not change. If a user sees more than two changes, list them under
   `For a user:`, at most 5 items of one sentence each.
2. **The numbers.** When the PR claims a gain in speed, memory or size. A PR
   without such a claim has no numbers part.
   - Results of the CI performance tests go in as a screenshot of the CI
     report, under one line that says what it compares. Never retype them
     into a table. An agent cannot attach an image, so the draft carries the
     line `[screenshot: CI performance report]` in its place. Beside it,
     write at most one sentence on the range of the gain and one on where the
     PR is not faster. Quote no result of a single test.
   - Numbers measured outside CI (sample queries, TPC-H, TPC-DS, JOB) go in a
     Markdown table of master, this PR and the speedup, under one line of setup
     (machine, threads, runs, what is excluded) and one sample query as SQL.
   - Say where the PR is not faster or is slower.
3. **`How it works:`** The idea of the change, for someone about to read the
   code. About 1,200 characters of prose, in this order:
   - The idea itself, in one paragraph of at most 5 sentences: what in
     master's design causes the cost or the limit, and the one move that
     removes it. Name the mechanism it relies on, such as SIMD registers or
     the L2 cache, and say what that is. A reader who has not seen the diff
     must be able to explain the idea back.
   - A pair of `text` diagrams captioned `master` and `this PR`, only when
     they show that idea: what happens to a row, a block or a request in
     each. A row says what happens, not which function runs. Cut a diagram
     that only maps old names to new names.
   - At most 3 numbered notes of 1-2 sentences. Each is a consequence of the
     idea that the diff does not show: where the gain comes from, an
     invariant, a choice and its reason.

   Say what a thing does before you name it, with at most one name from the
   code in a sentence. Constants, helper classes and the list of moved or
   removed functions stay in the diff.

The template follows, where the repository puts it: the changelog category
and, when the category needs one, an entry written for a user who upgrades.

When the body runs long, cut the notes of part 3 first. Parts 1 and 2 must stand
without part 3.

Diagrams are plain ASCII with aligned columns, about 12 rows at most, narrow
enough not to scroll on GitHub. A diagram holds no definitions and no
brackets. Define a term in the idea paragraph, where it counts toward the
limit.

## By kind of change

- **Refactor.** Part 1 says what is restructured. If a result or a limit
  changes as a side effect (for example a byte count near a limit), name it.
  No numbers part.
- **Refactor with a performance benefit.** A restructuring that also makes
  something faster or smaller. The title and the first sentence name the
  restructuring, and the rest of part 1 gives each gain: speed, memory,
  binary size. Part 2 shows the gain, and one note in part 3 says where it
  comes from.
- **Performance.** Part 1 names the queries that get faster and the range of
  the gain. Part 2 splits the claim by query shape. Part 3 explains the
  approach as an algorithm, not as intrinsics or compiler features.
- **Bug fix.** Part 1 gives the query and what the user saw. The cause goes
  in part 3, in 1-2 sentences. `Closes:` the issue.
- **Feature or setting.** Part 1 says what a user can do now, with one
  example, the default, and anything that stops working as before.

## Words

- Parts 1 and 2 need no definitions. They use plain words, and leave out any
  detail that would need a term from inside the subsystem. A name that the
  PR adds appears only in part 3, unless a user types it, such as a setting.
- Under `How it works:`, define every term before its first use ("an `ON`
  disjunct, one side of an `OR` in the join condition"). This includes words
  that feel ordinary to the author, such as "lane" or "chain".
- State a gain directly: "2x faster", "30% less time", "14 MiB smaller".
  Never as a share of the old time, or as a ratio that the reader has to
  invert. "N% faster" means N% more speed, so for a drop in time write "N%
  less time" or "Nx faster".
- Say concretely what happens: what is saved, copied or skipped, and when.
  Rewrite or cut a phrase that the reader has to decode, such as "gets its
  state back".
- Use the repository's own names in backticks. Name functions and classes.
  Never cite `file:line` or a commit SHA.
- One idea per sentence. Known thing first, new point last. `plain-prose`
  has the rest.
- One line per paragraph. No hard wrap.

## Leave out

- The story and the history: how the design was reached, earlier versions,
  "since the last review", commit lists, review threads, dead ends, a closed
  PR this one replaces. When a base PR merges, drop its part and its link
  without comment.
- A Tests section, the names and counts of added tests, which CI failures
  are unrelated, how or when something was measured.
- Statements that something does not change: results, settings, hashes,
  behavior.
- A reading order of files or functions.
- Promises of follow-up work. To explain scaffolding, link the open PR that
  uses it.
- A title line in the body, the `🤖 Generated with Claude Code` footer, the
  `🕵` marker, emoji, thanks and greetings.

## Workflow

1. **Gather.** The template and the repository's PR skill; the diff of the
   pushed head against its merge base; the live title and body, if any; the
   linked issues and PRs; the result files behind every number.
2. **Draft** in the shape above, or as the smallest edit of the live body.
3. **Passes.** `hari-voice` for the register, then `humanize` and
   `plain-prose` on the whole draft.
4. **Fact-check** each sentence against the code at the head, and each
   number against its result file. Remove what you cannot verify.
5. **Check.** Save the draft as `./tmp/pr-body.md` in the repository, and do
   not stage it. Run `python3 "<skill dir>/scripts/check_body.py"
   ./tmp/pr-body.md --title "<title>"`. For an update or a recast, add
   `--live <file>` with the body that is now on GitHub. Installed copies are
   symlinks, so resolve the skill directory with `realpath` first. Fix the
   draft until the script prints `OK`, and run it again after every later
   edit. The script counts sentences, words and rows, and finds what "Leave
   out" lists. It cannot tell whether the text is true or clear.
6. **Outsider checks**, for anything larger than a small change. Each uses a
   fresh subagent that sees nothing else.
   - The top: give it the title and parts 1 and 2. Ask what the PR does, how
     large the gain is and for which queries, and which terms it could not
     explain from the text. Names inside SQL do not count.
   - `How it works:`: give it the title and part 3. Ask it to explain in two
     sentences why the change works, and to list each sentence and diagram
     row that told it nothing.

   Fix what a reader got wrong or could not follow, then run that check once
   more with a new reader. Stop after the second round, or earlier when the
   answer matches the change and the list is empty. Report what is still on
   a list. Without a subagent, re-read each part alone and do not call the
   check independent.
7. **Present and stop.** The proposed title, apart from the body. The body in
   one fenced block, ready to paste. For an update, a diff against the live
   body first. Then one line each on: the head you checked against, where the
   numbers come from, the result of the check script, the outsider checks,
   and anything not verified. For a CI screenshot, give the report link and
   the tests to capture.
8. **Post** only when Hari explicitly asked, from a file. Re-read the live
   body and confirm that it matches and that the bot blocks survived.

## Model

ClickHouse/ClickHouse#129204 recast in this shape, abridged. It is not the
live body of that PR.

````markdown
Related: https://github.com/ClickHouse/ClickHouse/pull/128972

`sipHash128` is 1.2x to 2.6x faster on `String` and `FixedString` columns. It now hashes 8 strings side by side instead of one row at a time. The gain carries over to the `Nullable`, `LowCardinality`, `Array`, `Map` and `Tuple` types that contain such columns.

`clickhouse local` on m8g.24xlarge (Graviton 4), `max_threads = 1`, median of 5 runs:

```sql
SELECT count() FROM strings_0_15 WHERE NOT ignore(sipHash128(s)) SETTINGS max_threads = 1;
```

| Table | master | this PR | speedup |
|---|---|---|---|
| `strings_0_15` | 226 ms | 183 ms | 1.2x |
| `strings_16_64` | 103 ms | 57 ms | 1.8x |
| `strings_1000_2000` | 70 ms | 27 ms | 2.6x |
| `fixed_strings_16` | 80 ms | 38 ms | 2.1x |

How it works:

SipHash reads a string one 8-byte word at a time. The rounds of each word need the state that the previous word left, so one string has to be hashed in sequence. Different strings do not depend on each other, though. A SIMD register holds several values side by side, each in its own lane, and one instruction works on all lanes at once. So 8 strings are hashed together, and every round runs on all 8.

```text
master    string A: word 1 -> word 2 -> word 3, then string B, then string C
          one string at a time

this PR   strings A to H together: word 1 of all 8 -> word 2 of all 8 -> word 3 of all 8
          8 strings at a time, in the lanes of SIMD registers
```

1) A SIMD instruction works on every lane, so a lane whose string has ended still runs the rounds of each further word. Its state is saved before such a word and put back after it, so that work is wasted.
2) The wasted work grows when the strings of a group differ in length. So a `String` column is hashed in blocks of 256 rows, and a block is first sorted by length when that pays off.
3) On aarch64, 4 strings are in SIMD lanes and 4 in general registers, so that the SIMD units and the integer units both work. With AVX2 all 8 are in SIMD lanes.
````
