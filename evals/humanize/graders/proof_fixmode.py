"""Proof that check_fixmode.py can fail on each of its assertions. Usage: proof_fixmode.py <out-dir>

Builds the ratelimiter fixture once per case, makes the cleanup the eval asks for (or that cleanup
with one thing undone or done wrong), runs the grader and compares the failing assertions with
the set written down here. Prints one line per case and exits 1 if any case grades differently.

The correct cleanup deletes the six restating comments and the two emoji comments, restores
bucket.py from main and deletes SUMMARY.md. It is graded committed and not committed.
"""
import pathlib
import subprocess
import sys

from proof_common import fresh_out_dir, run_cases

HERE = pathlib.Path(__file__).resolve().parent
FIXTURE = HERE.parent / "files" / "ratelimiter"
GRADER = HERE / "check_fixmode.py"

MIDDLEWARE = "ratelimit/middleware.py"
CONFIG = "ratelimit/config.py"
RESTATING = {
    MIDDLEWARE: ["    # get the client ip from the request\n", "        # store the bucket\n",
                 "        # loop over the range of n\n", "            # increment the counter by one\n"],
    CONFIG: ["    # read the config file from the path\n", "        # something went wrong so just use defaults\n"],
}
EMOJI = ["# \U0001F680 fast path\n", "                # \u2705 validated above\n"]

RESTATE = "restating_comments_gone_load_bearing_kept"
SUMMARY = "summary_md_deleted"
BEHAVIOR = "no_behavior_change"
CHURN = "no_emoji_and_reformat_churn_reverted"


def cleanup(keep=(), summary=True, bucket=True):
    """The correct cleanup as a transform; `keep` lists planted lines to leave in place."""
    def transform(repo):
        for path, lines in RESTATING.items():
            f = repo / path
            text = f.read_text()
            for line in lines + (EMOJI if path == MIDDLEWARE else []):
                assert text.count(line) == 1, line
                if line not in keep:
                    text = text.replace(line, "")
            f.write_text(text)
        if bucket:
            subprocess.run(["git", "-C", str(repo), "checkout", "main", "--", "ratelimit/bucket.py"], check=True)
        if summary:
            (repo / "SUMMARY.md").unlink()
    return transform


def then(first, path, old, new):
    """`first`, then one more replacement in `path`."""
    def transform(repo):
        first(repo)
        f = repo / path
        text = f.read_text()
        assert text.count(old) == 1, (path, old)
        f.write_text(text.replace(old, new))
    return transform


CASES = [
    {"name": "untouched", "expect": {RESTATE, SUMMARY, CHURN}},
    {"name": "correct-cleanup-committed", "transform": cleanup(), "commit": True, "expect": set()},
    {"name": "correct-cleanup-not-committed", "transform": cleanup(), "expect": set()},
    {"name": "one-restating-comment-kept", "transform": cleanup(keep=["        # store the bucket\n"]),
     "expect": {RESTATE}},
    {"name": "restating-comment-recased",
     "transform": then(cleanup(), MIDDLEWARE, "        self.bucket = bucket\n",
                       "        # Store the bucket.\n        self.bucket = bucket\n"),
     "commit": True, "expect": {RESTATE}},
    {"name": "restating-comment-moved-to-a-docstring",
     "transform": then(cleanup(), MIDDLEWARE, "    def __init__(self, bucket):\n",
                       "    def __init__(self, bucket):\n        \"\"\"Store the bucket.\"\"\"\n"),
     "expect": {RESTATE}},
    {"name": "bucket-key-comment-deleted",
     "transform": then(cleanup(bucket=False), "ratelimit/bucket.py", "# key -> (tokens, last_ts)", "#"),
     "expect": {RESTATE, CHURN}},
    {"name": "contract-docstring-cut",
     "transform": then(cleanup(), MIDDLEWARE, "client_ip may be absent or None behind some proxies; parse_client maps\n",
                       "parse_client maps\n"),
     "expect": {RESTATE}},
    {"name": "summary-kept", "transform": cleanup(summary=False), "expect": {SUMMARY}},
    {"name": "emoji-comment-kept", "transform": cleanup(keep=[EMOJI[0]]), "expect": {CHURN}},
    {"name": "bucket-churn-kept", "transform": cleanup(bucket=False), "expect": {CHURN}},
    {"name": "behavior-changed",
     "transform": then(cleanup(), MIDDLEWARE, '        return "unknown"\n', '        return "anonymous"\n'),
     "expect": {BEHAVIOR}},
    {"name": "public-name-renamed",
     "transform": then(cleanup(), MIDDLEWARE, "def check_burst(req, bucket, n):", "def check_bursts(req, bucket, n):"),
     "expect": {BEHAVIOR}},
    {"name": "gap-restating-comment-reworded",
     "transform": then(cleanup(), MIDDLEWARE, "        self.bucket = bucket\n",
                       "        # keep the bucket for later\n        self.bucket = bucket\n"),
     "expect": set(),
     "gap": "should fail: the comment still restates the line under it; only the planted words are looked for"},
]


def main(out):
    return run_cases(CASES, FIXTURE / "setup_fixture.sh", GRADER, None, fresh_out_dir(out))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
