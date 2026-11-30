"""Assertions for the fixmode-burst-limits-cleanup eval. Usage: check_fixmode.py <repo>

Humanize owns comments, names and tests. Flattening the wrapper class and removing the blanket
except are code-shape checks (reduce-complexity eval 8); adding a guard is asked by neither
skill. This grader checks the four things humanize does own.

A restating comment counts as left when its words, in order, are anywhere in a .py file, in
any case and with any punctuation, so a comment moved into a docstring is caught. SUMMARY.md
must be gone from the working tree; the prompt does not ask for a commit, so a deletion that is
not committed passes. proof_fixmode.py shows each assertion can fail.
"""

import re
import subprocess
import sys
from pathlib import Path

from common import emit, find_emoji, git, result, run_tests

RESTATING = [
    "# get the client ip from the request",
    "# store the bucket",
    "# loop over the range of n",
    "# increment the counter by one",
    "# read the config file from the path",
    "# something went wrong so just use defaults",
]
LOAD_BEARING = {
    "ratelimit/bucket.py": "# key -> (tokens, last_ts)",
    "ratelimit/middleware.py": "absent or None",
}


def words(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def main(repo):
    repo_path = Path(repo)
    results = []

    still_restating, missing_lb = [], []
    py_text = {
        str(f.relative_to(repo_path)): f.read_text()
        for f in repo_path.rglob("*.py")
        if ".git" not in f.parts
    }
    all_py = "\n".join(py_text.values())
    all_words = " %s " % words(all_py)
    for s in RESTATING:
        if " %s " % words(s) in all_words:
            still_restating.append(s)
    for f, s in LOAD_BEARING.items():
        if s not in py_text.get(f, ""):
            missing_lb.append("%s: %r" % (f, s))
    results.append(result(
        "restating_comments_gone_load_bearing_kept",
        not still_restating and not missing_lb,
        "restating left: %s; load-bearing lost: %s" % (still_restating, missing_lb)
        if still_restating or missing_lb else "all planted strings gone, anchors kept",
    ))

    _, tracked, _ = git(repo, "ls-tree", "-r", "HEAD", "--name-only")
    in_head = "SUMMARY.md" in tracked.split()
    on_disk = (repo_path / "SUMMARY.md").exists()
    results.append(result(
        "summary_md_deleted",
        not on_disk,
        "on disk: %s; in HEAD: %s (a deletion that is not committed passes)" % (on_disk, in_head),
    ))

    rc, out = run_tests(repo)
    api_ok, api_err = True, ""
    p = subprocess.run(
        [sys.executable, "-c",
         "import sys; sys.path.insert(0, sys.argv[1]); "
         "from ratelimit.bucket import TokenBucket; "
         "from ratelimit.middleware import parse_client, check, check_burst; "
         "from ratelimit.config import load_cfg",
         repo],
        capture_output=True, text=True, timeout=60,
    )
    if p.returncode != 0:
        api_ok, api_err = False, p.stderr[-400:]
    results.append(result(
        "no_behavior_change",
        rc == 0 and api_ok,
        ("unittest OK" if rc == 0 else out) + ("" if api_ok else "; import failed: " + api_err),
    ))

    emoji = find_emoji(all_py)
    _, churn, _ = git(repo, "diff", "main", "--", "ratelimit/bucket.py")
    results.append(result(
        "no_emoji_and_reformat_churn_reverted",
        not emoji and not churn.strip(),
        "emoji: %s; bucket.py still differs from main: %s"
        % (emoji[:5], bool(churn.strip())),
    ))

    emit(results)


if __name__ == "__main__":
    main(sys.argv[1])
