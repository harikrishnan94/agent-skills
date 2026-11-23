import importlib.util
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/pr-description"
SCRIPT = SKILL / "scripts/check_body.py"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_body = load("check_body", SCRIPT)
single_file = load("single_file", ROOT / "tools/single_file.py")

LINKS = "Related: https://github.com/ClickHouse/ClickHouse/pull/128972\n"
TOP = ("`sipHash128` is 1.2x to 2.6x faster on `String` columns. "
       "It now hashes 8 strings side by side instead of one row at a time.\n")
NUMBERS = """`clickhouse local` on m8g.24xlarge, `max_threads = 1`, median of 5 runs:

```sql
SELECT count() FROM strings WHERE NOT ignore(sipHash128(s));
```

| Table | master | this PR | speedup |
|---|---|---|---|
| `strings_0_15` | 226 ms | 183 ms | 1.2x |
"""
IDEA = ("SipHash reads a string one 8-byte word at a time. "
        "Different strings do not depend on each other, so 8 strings are hashed together.\n")
DIAGRAM = """```text
master    string A: word 1 -> word 2, then string B
this PR   strings A to H together: word 1 of all 8 -> word 2 of all 8
```
"""
NOTES = """1) A lane whose string has ended still runs the rounds of each further word.
2) A `String` column is hashed in blocks of 256 rows.
"""
TEMPLATE = """### Changelog category (leave one):
- Performance Improvement

### Changelog entry (a [user-readable short description](https://example.com/guidelines.md) of the changes that goes into CHANGELOG.md):
`sipHash128` is 1.2x to 2.6x faster on `String` and `FixedString` columns.
"""
BOT = """<!-- CI automatic block start :ci_links: -->

---
Workflow [[PR](https://s3.amazonaws.com/reports/praktika.html?PR=1&sha=latest&name_0=PR)]
<!-- CI automatic block end :ci_links: -->
"""
SCREENSHOT = """CI performance tests, this PR against master:

[screenshot: CI performance report]

Joins with a small right table take 19% to 45% less time. A right table of 30 million keys takes the same time as on master.
"""


def body(links=LINKS, top=TOP, numbers=NUMBERS, idea=IDEA, diagram=DIAGRAM, notes=NOTES,
         template=TEMPLATE, bot=BOT):
    how = "\n".join(["How it works:\n", idea, diagram, notes]) if idea or diagram or notes else ""
    return "\n".join(part for part in (links, top, numbers, how, template, bot) if part)


class GoodBodies(unittest.TestCase):
    def test_full_body(self):
        self.assertEqual(check_body.problems_of(body()), [])

    def test_ci_numbers_as_a_screenshot(self):
        self.assertEqual(check_body.problems_of(body(numbers=SCREENSHOT)), [])

    def test_small_change(self):
        small = body(top="Insert into the `Join` tables without parallel replicas, so the test is stable.\n",
                     numbers="", idea="", diagram="", notes="")
        self.assertEqual(check_body.problems_of(small), [])

    def test_stack_line_does_not_count_as_part_1(self):
        top = ("Draft #130344 builds on this PR: it adds a second way to look up keys.\n\n"
               "The key lookup is now separate code. Master did both in one loop. "
               "Joins with a small right table take less time.\n")
        self.assertEqual(check_body.problems_of(body(top=top)), [])

    def test_for_a_user_list(self):
        top = TOP + "\nFor a user:\n\n1) The setting `x` is new.\n2) `LEFT` joins on long keys can be slower.\n"
        self.assertEqual(check_body.problems_of(body(top=top)), [])

    def test_code_span_is_one_word_and_does_not_end_a_sentence(self):
        top = ("The pass in `JoinRightColumns.h. Not a sentence end` sizes the arrays once, "
               "with `SETTINGS max_threads = 1, join_algorithm = 'hash'` as the only "
               "setting, and takes 0.046 s. Master took 0.082 s.\n")
        self.assertEqual(check_body.problems_of(body(top=top)), [])

    def test_model_in_the_skill_passes(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        model = re.search(r"^````markdown\n(.*?)^````$", text, re.S | re.M).group(1)
        self.assertIn("How it works:", model)
        self.assertEqual(check_body.problems_of(model), [])


class Problems(unittest.TestCase):
    def assertProblem(self, text, expected, **kwargs):
        problems = check_body.problems_of(text, **kwargs)
        self.assertTrue(any(expected in problem for problem in problems),
                        f"{expected!r} not in {problems}")

    def test_part_1_has_four_sentences(self):
        self.assertProblem(body(top=TOP.strip() + " It is fast. It is small.\n"),
                           "part 1 has 4 sentences")

    def test_part_1_sentence_is_too_long(self):
        at_the_limit = "The join " + "really " * 22 + "works.\n"
        self.assertEqual(check_body.problems_of(body(top=at_the_limit)), [])
        self.assertProblem(body(top="The join " + "really " * 23 + "works.\n"), "a sentence of 26 words")

    def test_part_1_opens_with_this_pr(self):
        self.assertProblem(body(top="This PR separates the key lookup from the match handling.\n"),
                           'opens with "This PR"')

    def test_statement_that_nothing_changes(self):
        for sentence in ("Query results do not change.", "The hashes are unchanged.",
                         "There is no new setting."):
            with self.subTest(sentence):
                self.assertProblem(body(top=TOP.strip() + " " + sentence + "\n"),
                                   "something does not change")

    def test_reading_order(self):
        self.assertProblem(body(notes=NOTES + "\nReading order: `A.h` -> `B.h`.\n"), "a reading order")

    def test_old_label(self):
        self.assertProblem(body().replace("How it works:", "For reviewers:"), "For reviewers:")

    def test_ci_table(self):
        table = "CI performance tests, this PR against master (seconds):\n\n| Test | master | PR |\n|---|---|---|\n| `a` | 0.082 | 0.046 |\n"
        self.assertProblem(body(numbers=table), "retyped into a table")

    def test_ratio_column(self):
        self.assertProblem(body(numbers=NUMBERS.replace("speedup", "ratio")), "`ratio` column")

    def test_three_sentences_beside_the_screenshot(self):
        self.assertProblem(body(numbers=SCREENSHOT.strip() + " No query is slower.\n"),
                           "3 sentences beside the screenshot")

    def test_single_test_result_beside_the_screenshot(self):
        numbers = SCREENSHOT.replace("take 19% to 45% less time", "take 0.046 s instead of 0.082 s")
        self.assertProblem(body(numbers=numbers), "result of a single test")

    def test_how_it_works_opens_with_a_diagram(self):
        self.assertProblem(body(idea=""), "must open with the idea")

    def test_idea_paragraph_has_six_sentences(self):
        self.assertProblem(body(idea="One. Two. Three. Four. Five. Six.\n"), "idea paragraph has 6 sentences")

    def test_four_notes(self):
        self.assertProblem(body(notes=NOTES + "3) Third.\n4) Fourth.\n"), "has 4 notes")

    def test_note_has_three_sentences(self):
        self.assertProblem(body(notes="1) One. Two. Three.\n"), "a note has more than 2 sentences")

    def test_how_it_works_is_too_long(self):
        self.assertProblem(body(idea="The loop does both jobs. " * 60 + "\n"), "characters of prose")

    def test_diagram_with_brackets(self):
        self.assertProblem(body(diagram=DIAGRAM.replace("string B", "string B (the next row)")),
                           "a diagram has brackets")

    def test_diagram_with_too_many_rows(self):
        rows = "".join(f"row {number}\n" for number in range(13))
        self.assertProblem(body(diagram=f"```text\n{rows}```\n"), "a diagram has 13 rows")

    def test_diagram_is_too_wide(self):
        self.assertProblem(body(diagram="```text\n" + "x" * 101 + "\n```\n"), "wider than 100")

    def test_scaffold_heading(self):
        self.assertProblem(body(top="## Before\n\n" + TOP), "`Before` heading")

    def test_title_line_in_the_body(self):
        self.assertProblem(body(links="# Faster sipHash128\n\n" + LINKS), "a title line in the body")

    def test_tests_part(self):
        self.assertProblem(body(notes=NOTES + "\nTests: `05462_sip_hash` covers it.\n"), "a Tests part")

    def test_footer_and_marker(self):
        self.assertProblem(body() + "\n\U0001F916 Generated with [Claude Code](https://claude.com/claude-code)\n",
                           "the Claude Code footer")
        self.assertProblem(body(top="\U0001F575 " + TOP), "a marker emoji")

    def test_file_line_reference(self):
        self.assertProblem(body(notes="1) See src/Interpreters/HashJoin.cpp:1383 for the loop.\n"),
                           "file:line reference")

    def test_commit_sha(self):
        self.assertProblem(body(notes="1) Measured at d08ade384b8 against master.\n"), "a commit SHA")

    def test_sha_in_a_url_or_code_span_is_fine(self):
        notes = "1) The report is at https://example.com/d08ade384b8 and `d08ade384b8` is a key.\n"
        self.assertEqual(check_body.problems_of(body(notes=notes)), [])

    def test_wrapped_paragraph(self):
        self.assertProblem(body(top="`sipHash128` is faster on `String` columns,\nbecause it hashes 8 strings.\n"),
                           "wrapped over 2 lines")

    def test_too_many_user_items(self):
        items = "".join(f"{number}) Item {number} is new.\n" for number in range(1, 7))
        self.assertProblem(body(top=TOP + "\nFor a user:\n\n" + items), "`For a user:` has 6 items")

    def test_user_item_has_two_sentences(self):
        self.assertProblem(body(top=TOP + "\nFor a user:\n\n1) The setting is new. It is off.\n"),
                           "more than one sentence")


class Title(unittest.TestCase):
    def test_good_titles(self):
        for title in ("Faster `sipHash128` on `String` and `FixedString` columns",
                      "Pack `String` join keys when the hash table outgrows the L2 cache",
                      "claude: allow `fetch_ci_report.js` in the settings"):
            with self.subTest(title):
                self.assertEqual(check_body.check_title(title), [])

    def test_bad_titles(self):
        cases = {
            "Faster hash joins " + "on wide keys " * 7: "characters",
            "Faster hash joins.": "ends with a period",
            "fix(join): handle NULL keys": "commit-type prefix",
            "Fix the regression of #104285 in hash joins": "issue or PR number",
            "Make hash joins 45% faster on small tables": "measured number",
        }
        for title, expected in cases.items():
            with self.subTest(title):
                self.assertTrue(any(expected in problem for problem in check_body.check_title(title)))

    def test_number_in_a_code_span_is_fine(self):
        self.assertEqual(check_body.check_title("Add `sipHash128` for `FixedString(16)` keys"), [])


class LiveBody(unittest.TestCase):
    def test_bot_block_kept(self):
        self.assertEqual(check_body.problems_of(body(), live="old text\n\n" + BOT), [])

    def test_bot_block_changed(self):
        problems = check_body.problems_of(body(bot=BOT.replace("PR=1", "PR=2")), live=BOT)
        self.assertTrue(any("bot block" in problem for problem in problems))

    def test_bot_block_dropped(self):
        problems = check_body.problems_of(body(bot=""), live=BOT)
        self.assertTrue(any("bot block" in problem for problem in problems))

    def test_text_inside_a_bot_block_is_not_checked(self):
        bot = BOT.replace("---", "Reading order: not ours.\nThe results do not change.")
        self.assertEqual(check_body.problems_of(body(bot=bot)), [])


class CommandLine(unittest.TestCase):
    def run_script(self, *args, stdin=None):
        return subprocess.run([sys.executable, str(SCRIPT), *args], input=stdin,
                              capture_output=True, text=True)

    def test_ok(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "body.md"
            path.write_text(body(), encoding="utf-8")
            result = self.run_script(str(path), "--title", "Faster `sipHash128` on `String` columns")
        self.assertEqual((result.returncode, result.stdout), (0, "OK\n"))

    def test_problems_from_stdin(self):
        result = self.run_script("-", "--title", "Faster joins.", stdin=body(idea=""))
        self.assertEqual(result.returncode, 1)
        self.assertIn("- `How it works:` must open with the idea", result.stdout)
        self.assertIn("- the title ends with a period", result.stdout)

    def test_missing_file(self):
        result = self.run_script("/nonexistent/body.md")
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot read", result.stderr)


class SkillFiles(unittest.TestCase):
    def test_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        front = re.match(r"---\n(.*?)\n---\n", text, re.S).group(1)
        self.assertRegex(front, r"(?m)^name: pr-description$")
        self.assertRegex(front, r"(?m)^description: ")

    def test_skill_names_the_script_and_its_limits(self):
        text = " ".join((SKILL / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("scripts/check_body.py", text)
        for limit in (f"at most {check_body.TOP_SENTENCES} sentences of at most "
                      f"{check_body.SENTENCE_WORDS} words",
                      f"at most {check_body.IDEA_SENTENCES} sentences",
                      f"At most {check_body.NOTES} numbered notes of 1-{check_body.NOTE_SENTENCES} sentences",
                      f"at most {check_body.USER_ITEMS} items of one sentence",
                      f"about {check_body.DIAGRAM_ROWS} rows at most"):
            with self.subTest(limit):
                self.assertIn(limit, text)

    def test_readme_lists_the_skill(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("[`pr-description`](skills/pr-description/SKILL.md)", readme)

    def test_single_file_copy_builds(self):
        text = single_file.build("pr-description")
        self.assertIn("## Checker script", text)
        self.assertIn("```python check_body.py", text)
        self.assertNotIn("scripts/check_body.py", text)


if __name__ == "__main__":
    unittest.main()
