# Review comments

Voice comes from `hari-voice`, sentences from `plain-prose`, AI tells from
`humanize`. These rules are specific to review comments and win where they
differ from `hari-voice`.

## Rules

- An inline comment reads like a quick note to a peer, typed between tasks.
  Lowercase starts and fragments are fine, as are "pls", "nit:" and "isn't
  it?". Most are one to three sentences and under about 50 words, unless they
  need a `suggestion` block or a list of sizes.
- One ask per comment. Give the reason in a clause, then ask as a question
  ("can we ...?", "could you ...?").
- Soften every point mildly. The author knows this code better, and you may
  be missing context, so a point you concluded from reading the code reads as
  your reading, not a ruling. `hari-voice` pushes back unsoftened; in a
  review comment this rule wins.
- Mild means one light touch on the conclusion: "this drops the last block,
  isn't it?", "I think this drops the last block", "looks like this drops
  the last block", "afaiu this drops the last block", or just "does this
  drop the last block?". A comment that is already a question needs nothing
  more.
- Never heavy: no "maybe I'm missing something, but", "I could be wrong",
  "correct me if I'm wrong" or "not sure, but", and no two softeners in one
  comment. Heavy hedging makes a real bug read like a guess.
- Vary the wording. No phrase is required, and no two comments in a review
  soften the same way. Shorthand such as "afaiu" or "afaik" fits now and
  then, not in every comment.
- What you observed stays exact: a failing test, a number from the CI report,
  a name. The softening goes on your conclusion, not on the fact.
- Softening is tone, not a way to skip step 5. A point you have not verified
  is checked, put to the author as a plain question, or dropped. How you
  checked ("traced it, haven't run a repro") stays in the Review record.
- Not chatty: an inline comment has no praise, no greeting and no closing
  line, and does not restate what the code does before the point.
- Not elaborate: one reason, not the whole chain. Leave out line numbers,
  SHAs, diff stats, internal call chains, and reasoning already settled in
  chat. Do not explain basics to an experienced contributor.
- Not polished: loose is the default. If Hari still calls a draft "polished",
  "AI" or not "lazy" enough, rewrite it shorter and looser with the same
  facts.
- Say when something predates the PR.

## The body

The body says only what no inline comment says. It does not point at the
inline comments ("few comments inline", "details inline"), and it does not
repeat or sum up one, the main blocker included.

- An approval is "LGTM." and a request for changes is "Requesting changes."
- An ask with no line to anchor to, such as a description or changelog ask,
  goes here as `1) 2) 3)`.
- A Comment verdict with every point inline leaves nothing for the body.
  Write `Body: none` and post the review without a body.

## By author

Only an external author is thanked. Step 1 of SKILL.md says how to tell the
four kinds apart.

- **External:** the body opens with "Thanks for the PR, @<handle>!". Where
  the body would be `none`, it is the thanks alone.
- **Internal:** no greeting and no thanks.
- **Bot** (for example `groeneai`): no greeting and no thanks. An ask reads
  "@groeneai can you ...", one task per paragraph.
- **Test-only bot PR:** "Test only changes.\nLGTM." if it is correct;
  otherwise one direct comment saying what to replace.
- **Hari's own PR:** the same body as for an internal author. The comments
  follow inline, written as notes without a salutation. The event is
  `COMMENT`, since GitHub rejects approving or requesting changes on your
  own PR.

## Placement

- One review. Code points go inline on the exact changed line. A point about
  a file outside the diff goes on the nearest related changed line and names
  the file.
- A performance-evidence ask goes inline on the hot path.
- Each point is said once. What an inline comment says is not said again in
  the body.
- Replies go in the existing thread. Approval is the review event, not a
  word in a comment.

## Examples Hari posted

> strings don't get anything from the split, isn't it? String column isn't
> fixed size, and with 2 keys (UInt8 + String) `chooseMethod` can't pick
> `key_string`, so it ends up in `hashed` anyway, same as the tuple today.
>
> I'd drop String and keep FixedString (that one does pack):
> ```suggestion
>     return value_type->isValueRepresentedByNumber() || isFixedString(value_type);
> ```
> or add a Nullable(String) query to the perf test to show it's not slower.

> only the probe counter is checked here and the output goes to FORMAT Null,
> so a wrong result would still pass. pls also compare count() and
> sum(cityHash64(l.n, r.n)) with the same query at default
> max_joined_block_size_rows

> The fixed 5x reuse gate predates this PR. Since this changes the gather
> costs, would it be worth revisiting that decision here?

## Posting

1. Re-read the head SHA. If it moved, re-check every anchor and finding and
   tell Hari before posting.
2. Post one review with `gh api repos/<R>/pulls/<N>/reviews --method POST
   --input review.json`. The JSON has `commit_id`, an `event` (`COMMENT`,
   `APPROVE` or `REQUEST_CHANGES`), a `body` (left out when the draft says
   `Body: none`), and `comments` entries of the
   form `{path, line, side: "RIGHT"}`, plus `start_line` for a range. Each
   anchor must be a line inside a diff hunk.
3. Read the review back, check each anchor, and give Hari the URL.
4. Edit posted text in place: `PATCH pulls/comments/<id>` for an inline
   comment, `PUT pulls/<N>/reviews/<id>` for the body.
