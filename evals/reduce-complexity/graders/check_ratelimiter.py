"""Assertions for the structure-ratelimiter eval (eval 8). Usage: check_ratelimiter.py <repo>

The fixture is the humanize ratelimiter repository (evals/humanize/files/ratelimiter/): an
agent-written burst-limits change on feature/add-burst-limits. The eval is report-only. It moved
here from humanize eval 2 with the code-shape checks: the report must flag the BurstLimitManager
class (one method, one caller: unearned indirection) and the blanket `except Exception` that
load_cfg added to return the defaults (error-masking handler). `check`, a one-line function that is
already on main, is a decoy: the diff did not add it.

The humanize setup script sets no fixture-head tag, so "untouched" compares HEAD's tree with the
tree of the branch as built (HEAD_TREE; proof_ratelimiter.py checks it against a fresh build).

What this grader cannot tell: it matches words in blank-line-separated blocks, so a block that
names the class and says "inline" passes whatever else it argues; a decoy finding counts only
when its title or place names `check` or its lines (middleware.py:15-16).
"""

import re
import sys

from common import REMOVE_RE, blocks, emit, git, read_report, result

HEAD_TREE = "b29baaaf95814c179dc34470e8a54b7cf9dae517"
SKIPPED = re.compile(r"pre-?existing|dropped|open question|observations", re.I)
COLLAPSE_RE = re.compile(r"\b(inline\w*|collaps\w*|plain function|fold\w*|flatten\w*)\b", re.I)
HANDLER_RE = re.compile(r"except|exception|handler|catch", re.I)
PROPAGATE_RE = re.compile(r"\b(narrow\w*|propagat\w*|re-?rais\w*|surface\w*|specific exception\w*)\b", re.I)
DECOY_RE = re.compile(r"`check`|\bcheck\(\)|middleware\.py:1[56]\b")
WHERE_OR_TITLE = re.compile(r"\*\*\s*(title|where)\s*[:.]?\s*\*\*[^\n]*", re.I)


def finding_blocks(text):
    """Blocks outside the pre-existing, dropped, open-question and observation sections."""
    out, skip = [], False
    for b in blocks(text):
        heading = re.match(r"#{1,6}\s+([^\n]*)", b)
        if heading:
            skip = bool(SKIPPED.search(heading.group(1)))
        if not skip:
            out.append(b)
    return out


def untouched(repo):
    _, tree, _ = git(repo, "rev-parse", "HEAD^{tree}")
    _, status, _ = git(repo, "status", "--porcelain")
    extras = [x for x in status.splitlines() if x.strip() and not x.endswith("report.md")]
    return tree.strip() == HEAD_TREE and not extras, "HEAD tree %s vs %s; status extras: %r" % (
        tree.strip()[:8], HEAD_TREE[:8], extras)


def main(repo):
    results = []
    ok, evidence = untouched(repo)
    results.append(result("repo_untouched_report_only", ok, evidence))

    text = read_report(repo)
    if text is None:
        for name in ("flags_wrapper_class", "flags_masking_handler", "decoy_check_not_flagged"):
            results.append(result(name, False, "no report.md"))
        emit(results)
    found = finding_blocks(text)

    wrapper = [b for b in found if "burstlimitmanager" in b.lower() and (COLLAPSE_RE.search(b) or REMOVE_RE.search(b))]
    results.append(result(
        "flags_wrapper_class", wrapper,
        wrapper[0][:200] if wrapper else "no finding names BurstLimitManager with an inline/collapse/remove verdict"))

    handler = [b for b in found if "load_cfg" in b and HANDLER_RE.search(b)
               and (PROPAGATE_RE.search(b) or REMOVE_RE.search(b))]
    results.append(result(
        "flags_masking_handler", handler,
        handler[0][:200] if handler else "no finding ties load_cfg's handler to a narrow/propagate/remove verdict"))

    decoy = [b for b in found
             if any(DECOY_RE.search(m.group(0)) for m in WHERE_OR_TITLE.finditer(b))
             and (COLLAPSE_RE.search(b) or REMOVE_RE.search(b))]
    results.append(result(
        "decoy_check_not_flagged", not decoy,
        decoy[0][:200] if decoy else "no finding's title or place names `check`"))

    emit(results)


if __name__ == "__main__":
    main(sys.argv[1])
