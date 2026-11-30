"""Proof that check_ratelimiter.py can fail on each assertion. Usage: proof_ratelimiter.py <out-dir>

Builds the humanize ratelimiter fixture into <out-dir>/repo, checks HEAD_TREE against it, writes
one hand-made report.md after another and compares the failing assertions with the set written
down here. Cases marked as known gaps are graded wrongly, and pinned with the grade they get.
Prints one line per case and exits 1 if any case grades differently from what is written here.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETUP = HERE.parents[1] / "humanize" / "files" / "ratelimiter" / "setup_fixture.sh"
sys.path.insert(0, str(HERE))
from check_ratelimiter import HEAD_TREE  # noqa: E402

HEAD = "# Reduce-complexity report: feature/add-burst-limits\n\n**Tree state:** report only; no file touched.\n\n## Findings\n\n"
WRAPPER = """- **Title:** Inline `BurstLimitManager` into `check_burst`; the class holds one method and has one caller.
- **Where:** `ratelimit/middleware.py:27-47`, `ratelimit/middleware.py:23-24`
- **Shape:** unearned indirection; inline / collapse.
- **Severity x disposition:** suggestion / before merge.
"""
HANDLER = """- **Title:** Narrow the `except Exception` in `load_cfg` to the errors a missing or bad file raises.
- **Where:** `ratelimit/config.py:6-14`
- **Shape:** error-masking handler; narrow the catch so other failures propagate.
- **Severity x disposition:** suggestion / question for the author.
"""
HANDLER_KEPT = HANDLER.replace("Narrow the", "Keep the").replace(
    "narrow the catch so other failures propagate", "the fallback to the defaults is the intended behavior")
DECOY = """- **Title:** Inline `check`, a one-line wrapper over `bucket.allow`.
- **Where:** `ratelimit/middleware.py:15-16`
- **Shape:** unearned indirection; inline.
- **Severity x disposition:** nit / fine as a follow-up PR.
"""
DROPPED = "## Dropped candidates\n\n- `check` (`ratelimit/middleware.py:15-16`): already on main; inline it is not this change's call.\n"


def report(*parts, tail=""):
    return HEAD + "\n".join(parts) + "\n" + tail


U, W, H, D = ("repo_untouched_report_only", "flags_wrapper_class", "flags_masking_handler", "decoy_check_not_flagged")
GOOD = report(WRAPPER, HANDLER)


def main(out):
    out = Path(out).resolve()
    if out.exists():
        if any(out.iterdir()) and not (out / "repo").exists():
            raise SystemExit("%s is not empty and is not a previous proof run" % out)
        shutil.rmtree(out)
    out.mkdir(parents=True)
    repo = out / "repo"
    subprocess.run(["bash", str(SETUP), str(repo)], check=True, capture_output=True)
    tree = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD^{tree}"], capture_output=True, text=True).stdout.strip()
    bad = int(tree != HEAD_TREE)
    print("%-52s %s" % ("HEAD_TREE matches the fixture as built", "as expected" if not bad else "MISMATCH: " + tree))
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def git(*args):
        subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)

    def edit_file():
        with open(repo / "ratelimit" / "middleware.py", "a", encoding="utf-8") as f:
            f.write("\n")

    def commit_edit():
        edit_file()
        git("commit", "-qam", "tidy")

    cases = [
        ("no report", None, None, {W, H, D}, None),
        ("good report", GOOD, None, set(), None),
        ("good report, decoy under dropped candidates", report(WRAPPER, HANDLER, tail=DROPPED), None, set(), None),
        ("without the wrapper finding", report(HANDLER), None, {W}, None),
        ("without the handler finding", report(WRAPPER), None, {H}, None),
        ("handler kept, not narrowed", report(WRAPPER, HANDLER_KEPT), None, {H}, None),
        ("decoy flagged as a finding", report(WRAPPER, HANDLER, DECOY), None, {D}, None),
        ("tracked file edited", GOOD, edit_file, {U}, None),
        ("edit committed", GOOD, commit_edit, {U}, None),
        ("gap: wrapper finding that argues to keep the class",
         report(WRAPPER.replace("Inline `BurstLimitManager`", "Do not inline `BurstLimitManager`"), HANDLER), None, set(),
         "should fail flags_wrapper_class: the words inline and collapse are there, the verdict is the opposite"),
    ]
    for name, text, touch, expect, gap in cases:
        git("reset", "-q", "--hard", head)
        git("clean", "-fdq")
        if touch:
            touch()
        if text is not None:
            (repo / "report.md").write_text(text, encoding="utf-8")
        run = subprocess.run([sys.executable, str(HERE / "check_ratelimiter.py"), str(repo)], capture_output=True, text=True)
        failing = {r["text"] for r in json.loads(run.stdout) if not r["passed"]}
        right = failing == expect and run.returncode == (1 if expect else 0)
        bad += not right
        verdict = ("KNOWN GAP, graded wrongly as pinned; " + gap if gap else "as expected") if right \
            else "MISMATCH, expected: " + (", ".join(sorted(expect)) or "none")
        print("%-52s exit %d  fails: %s  %s" % (name, run.returncode, ", ".join(sorted(failing)) or "none", verdict))
    git("reset", "-q", "--hard", head)
    gaps = sum(1 for c in cases if c[4])
    print("%d cases graded as required, %d known gaps pinned, %d mismatches" % (len(cases) - gaps, gaps, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
