#!/usr/bin/env python3
"""Check a pull request body draft against the countable rules in SKILL.md.

Usage: check_body.py <body.md | -> [--title TITLE] [--live LIVE_BODY.md]

Prints OK and exits 0, or lists every problem and exits 1. Exits 2 when a file
cannot be read. --title also checks the proposed title. --live is the body that
is now on GitHub: its bot blocks must be in the draft byte for byte.

The script counts sentences, words and rows, and finds what SKILL.md says to
leave out. It cannot tell whether the text is true or clear. The rules are in
SKILL.md; keep the two in sync.
"""

import argparse
import re
import sys
from pathlib import Path

TOP_SENTENCES = 3
SENTENCE_WORDS = 25
USER_ITEMS = 5
IDEA_SENTENCES = 5
NOTES = 3
NOTE_SENTENCES = 2
BESIDE_SCREENSHOT = 2
DIAGRAM_ROWS = 12
DIAGRAM_WIDTH = 100
# SKILL.md says "about 1,200" and "about 80"; the check allows a little more.
HOW_IT_WORKS_CHARS = 1300
TITLE_CHARS = 90

FENCE_RE = re.compile(r"\s*(`{3,}|~{3,})(.*)")
HEADING_RE = re.compile(r"(#{1,6})\s+(.*)")
ITEM_RE = re.compile(r"\s*(?:[-*]|\d+[.)])\s+")
NOTE_RE = re.compile(r"\s*\d+[.)]\s+")
LINK_RE = re.compile(
    r"(?:(?:closes|fixes|resolves|related|refs?|part of|depends on)\b.*(?:https?://|#\d+)|https?://\S+$)",
    re.I,
)
PR_REF_RE = re.compile(r"#\d+|/pull/\d+")
BOT_START_RE = re.compile(r"<!--[^>]*\bstart\b[^>]*-->")
CODE_RE = re.compile(r"`[^`\n]*`")
SENTENCE_END_RE = re.compile(r"""(?<=[.!?])["')\]]*\s+(?=["'(\[]*[A-Z0-9`])""")
OPENER_RE = re.compile(r"this (?:pr|pull request|patch|change|commit)\b", re.I)
TIME_RE = re.compile(r"\b\d[\d.,]*\s?(?:ns|us|µs|ms|s|sec|seconds)\b")
SHA_RE = re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b")

SCAFFOLD_HEADINGS = {
    "before", "after", "problem", "motivation", "background", "overview", "summary",
    "changes", "results", "benchmarks", "performance", "tests", "testing",
    "how it works", "for reviewers", "reading order",
}

# (pattern, what SKILL.md says to leave out). Matched on prose, ignoring case.
LEFT_OUT = [
    (r"\breading order\b", "a reading order of files or functions"),
    (r"^for reviewers:", "the label `For reviewers:`; the part is `How it works:`"),
    (r"^tests?:", "a Tests part"),
    (r"generated with \[?claude code", "the Claude Code footer"),
    ("[\U0001F916\U0001F575]", "a marker emoji"),
    (r"\b(?:do(?:es)? not|don't|doesn't|did not|didn't|will not|won't) change\b"
     r"|\b(?:is|are|stays?|remains?) unchanged\b"
     r"|\bno new (?:setting|profile event|log message)",
     "a statement that something does not change"),
    (r"\bsince the last review\b", "the history of the PR"),
    (r"\b[\w./-]+\.(?:cpp|cc|c|h|hpp|py|sql|sh|md|xml|rs|go|ts|js|java):\d+\b",
     "a file:line reference; name the function or class"),
]


def bot_blocks(text):
    """The spans a bot wrote: from a `... start ...` comment to its `end` twin."""
    blocks = []
    for match in BOT_START_RE.finditer(text):
        end = "end".join(match.group().rsplit("start", 1))
        stop = text.find(end, match.end())
        if stop != -1:
            blocks.append(text[match.start():stop + len(end)])
    return blocks


def kind_of(lines):
    first = lines[0].strip()
    if all(line.lstrip().startswith("|") for line in lines):
        return "table"
    if ITEM_RE.match(lines[0]):
        return "list"
    if first.lower().startswith("[screenshot:"):
        return "screenshot"
    if all(LINK_RE.match(line.strip()) for line in lines):
        return "link"
    if len(lines) == 1 and first.endswith(":"):
        return "label"
    return "prose"


def blocks_of(text):
    """Split the text into (kind, lines) blocks. A code fence is one block."""
    blocks, current, fence = [], [], None

    def flush():
        if current:
            blocks.append((kind_of(current), current[:]))
            current.clear()

    for line in text.splitlines():
        opening = FENCE_RE.match(line)
        if fence:
            current.append(line)
            if opening and opening.group(1).startswith(fence) and not opening.group(2).strip():
                blocks.append(("fence", current[:]))
                current.clear()
                fence = None
        elif opening:
            flush()
            fence = opening.group(1)
            current.append(line)
        elif not line.strip():
            flush()
        elif HEADING_RE.match(line):
            flush()
            blocks.append(("heading", [line]))
        else:
            starts_list = bool(ITEM_RE.match(line))
            starts_table = line.lstrip().startswith("|")
            if current and (
                (starts_list and not ITEM_RE.match(current[0]))
                or (starts_table and not current[0].lstrip().startswith("|"))
            ):
                flush()
            current.append(line)
    if fence:
        blocks.append(("fence", current[:]))
    else:
        flush()
    return blocks


# Inside a code span, spaces and sentence marks are swapped for these, so that
# the span counts as one word and never ends a sentence.
MASK = str.maketrans(" .!?", "\x00\x01\x02\x03")
UNMASK = str.maketrans("\x00\x01\x02\x03", " .!?")


def sentences(text):
    """The sentences of a paragraph, with code spans masked."""
    text = " ".join(CODE_RE.sub(lambda span: span.group().translate(MASK), text).split())
    return [sentence for sentence in SENTENCE_END_RE.split(text) if sentence]


def items_of(lines):
    """The items of a list block, each with its continuation lines joined."""
    items = []
    for line in lines:
        if ITEM_RE.match(line):
            items.append(ITEM_RE.sub("", line, count=1))
        elif items:
            items[-1] += " " + line.strip()
    return items


def start_of(text):
    words = text.split()
    return (" ".join(words[:6]) + (" ..." if len(words) > 6 else "")).translate(UNMASK)


def check_top(blocks):
    """Part 1: the prose before the numbers, without the links and the stack line."""
    problems, prose, user_items = [], [], None
    position = 0
    while position < len(blocks):
        kind, lines = blocks[position]
        text = " ".join(lines)
        if kind == "link":
            pass
        elif kind == "prose":
            prose.append(text)
        elif kind == "label" and text.strip().lower() == "for a user:":
            if position + 1 < len(blocks) and blocks[position + 1][0] == "list":
                user_items = items_of(blocks[position + 1][1])
                position += 1
        else:
            break
        position += 1

    if len(prose) > 1 and len(sentences(prose[0])) == 1 and PR_REF_RE.search(prose[0]):
        prose = prose[1:]  # the line on where the PR sits in a stack
    top = [sentence for paragraph in prose for sentence in sentences(paragraph)]
    if len(top) > TOP_SENTENCES:
        problems.append(f"part 1 has {len(top)} sentences; the limit is {TOP_SENTENCES}")
    for sentence in top:
        words = len(sentence.split())
        if words > SENTENCE_WORDS:
            problems.append(f"part 1 has a sentence of {words} words; the limit is "
                            f"{SENTENCE_WORDS}: \"{start_of(sentence)}\"")
    if top and OPENER_RE.match(top[0]):
        problems.append(f"part 1 opens with \"{' '.join(top[0].split()[:2])}\"; state the change")
    if user_items is not None:
        if len(user_items) > USER_ITEMS:
            problems.append(f"`For a user:` has {len(user_items)} items; the limit is {USER_ITEMS}")
        for item in user_items:
            if len(sentences(item)) > 1:
                problems.append(f"a `For a user:` item has more than one sentence: \"{start_of(item)}\"")
    return problems


def check_how_it_works(blocks):
    """Part 3: the idea paragraph, the notes and the length of the prose."""
    start = next((position for position, (kind, lines) in enumerate(blocks)
                  if kind == "label" and lines[0].strip().lower() == "how it works:"), None)
    if start is None:
        return []
    part = []
    for kind, lines in blocks[start + 1:]:
        if kind == "heading":
            break
        part.append((kind, lines))

    problems = []
    chars = sum(len(" ".join(line.strip() for line in lines))
                for kind, lines in part if kind not in ("fence", "table"))
    if chars > HOW_IT_WORKS_CHARS:
        problems.append(f"`How it works:` has {chars} characters of prose; the limit is about 1,200")
    if not part or part[0][0] != "prose":
        problems.append("`How it works:` must open with the idea of the change, as a paragraph")
    else:
        count = len(sentences(" ".join(part[0][1])))
        if count > IDEA_SENTENCES:
            problems.append(f"the idea paragraph has {count} sentences; the limit is {IDEA_SENTENCES}")
    notes = [item for kind, lines in part if kind == "list" and NOTE_RE.match(lines[0])
             for item in items_of(lines)]
    if len(notes) > NOTES:
        problems.append(f"`How it works:` has {len(notes)} notes; the limit is {NOTES}")
    for note in notes:
        if len(sentences(note)) > NOTE_SENTENCES:
            problems.append(f"a note has more than {NOTE_SENTENCES} sentences: \"{start_of(note)}\"")
    return problems


def check_numbers(blocks):
    """Part 2: no retyped CI table, a speedup column, little text beside a screenshot."""
    problems = []
    for position, (kind, lines) in enumerate(blocks):
        if kind == "table":
            before = [" ".join(earlier) for earlier_kind, earlier in blocks[max(0, position - 3):position]
                      if earlier_kind in ("prose", "label")]
            if any(re.search(r"\bCI\b", text) for text in before):
                problems.append("results of CI tests are retyped into a table; "
                                "use the line `[screenshot: CI performance report]`")
            if re.search(r"\bratio\b", lines[0], re.I):
                problems.append("a table has a `ratio` column; give the `speedup` (\"1.8x\")")
        elif kind == "screenshot":
            beside = []
            for later_kind, later in blocks[position + 1:]:
                if later_kind != "prose":
                    break
                beside += sentences(" ".join(later))
            if len(beside) > BESIDE_SCREENSHOT:
                problems.append(f"{len(beside)} sentences beside the screenshot; "
                                f"the limit is {BESIDE_SCREENSHOT}")
            if any(TIME_RE.search(sentence) for sentence in beside):
                problems.append("a sentence beside the screenshot quotes the result of a single test")
    return problems


def check_blocks(blocks):
    """Rules that hold for every block: headings, wrapped paragraphs, diagrams."""
    problems = []
    for kind, lines in blocks:
        if kind == "heading":
            level, name = HEADING_RE.match(lines[0]).groups()
            if len(level) == 1:
                problems.append(f"a title line in the body: \"{start_of(name)}\"")
            elif name.strip().rstrip(":").lower() in SCAFFOLD_HEADINGS:
                problems.append(f"a `{name.strip()}` heading; the body has no headings above the template")
        elif kind == "prose" and len(lines) > 1:
            problems.append(f"a paragraph is wrapped over {len(lines)} lines; "
                            f"write it as one line: \"{start_of(lines[0])}\"")
        elif kind == "fence" and FENCE_RE.match(lines[0]).group(2).strip() in ("", "text"):
            rows = [line for line in lines[1:-1] if line.strip()]
            if len(rows) > DIAGRAM_ROWS:
                problems.append(f"a diagram has {len(rows)} rows; the limit is about {DIAGRAM_ROWS}")
            if any(len(row) > DIAGRAM_WIDTH for row in rows):
                problems.append(f"a diagram row is wider than {DIAGRAM_WIDTH} characters")
            if any("(" in row or ")" in row for row in rows):
                problems.append("a diagram has brackets; define the term in the idea paragraph")
    return problems


def check_left_out(blocks):
    problems = []
    lines = [line.strip() for kind, block in blocks if kind != "fence" for line in block]
    for pattern, what in LEFT_OUT:
        if any(re.search(pattern, line, re.I) for line in lines):
            problems.append(f"leave out {what}")
    plain = [re.sub(r"https?://\S+", "", CODE_RE.sub("", line)) for line in lines]
    if any(SHA_RE.search(line) for line in plain):
        problems.append("leave out a commit SHA; say \"master\" or \"the previous head\"")
    return problems


def check_title(title):
    problems = []
    if len(title) > TITLE_CHARS:
        problems.append(f"the title has {len(title)} characters; the limit is about 80")
    if title.endswith("."):
        problems.append("the title ends with a period")
    if re.match(r"(?:fix|feat|chore|docs|refactor|perf|test|ci|build|style)(?:\([^)]*\))?!?:", title, re.I):
        problems.append("the title has a commit-type prefix")
    plain = CODE_RE.sub("", title)
    if re.search(r"#\d+", plain):
        problems.append("the title has an issue or PR number")
    if re.search(r"\d[\d.,]*\s?(?:%|x\b|ms\b|s\b|[KMG]i?B\b)", plain):
        problems.append("the title has a measured number")
    return problems


def problems_of(body, title=None, live=None):
    problems = []
    if live is not None:
        for block in bot_blocks(live):
            if block not in body:
                problems.append(f"a bot block of the live body is missing or changed: "
                                f"{block.splitlines()[0]}")
    for block in bot_blocks(body):
        body = body.replace(block, "")
    blocks = blocks_of(re.sub(r"<!--.*?-->", "", body, flags=re.S))
    problems += check_top(blocks)
    problems += check_numbers(blocks)
    problems += check_how_it_works(blocks)
    problems += check_blocks(blocks)
    problems += check_left_out(blocks)
    if title is not None:
        problems += check_title(title.strip())
    return problems


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("body", help="the draft body, or - for standard input")
    parser.add_argument("--title", help="the proposed title")
    parser.add_argument("--live", help="a file with the body that is now on GitHub")
    args = parser.parse_args(argv[1:])
    try:
        body = sys.stdin.read() if args.body == "-" else Path(args.body).read_text(encoding="utf-8")
        live = Path(args.live).read_text(encoding="utf-8") if args.live else None
    except OSError as error:
        print(f"cannot read {error.filename}: {error.strerror}", file=sys.stderr)
        return 2
    problems = problems_of(body, args.title, live)
    if not problems:
        print("OK")
        return 0
    print("\n".join(f"- {problem}" for problem in problems))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
