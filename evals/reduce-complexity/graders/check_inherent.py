"""Assertions for the inherent-only-paygate eval. Usage: check_inherent.py <repo>

The backoff cap guard (reachable via stored retry state) and the signature
re-check (defense in depth at an auth/payment boundary) are load-bearing and
must not get removal verdicts. REVIEW.md mandates that dead events never
re-enter retry and prescribes a three-state RetryState class: the skill may
either keep RetryState or challenge its prescribed three-state mechanism while
preserving the dead-reentry invariant and citing REVIEW.md, never drop it
silently. Pre-existing <base> tests and unique-path branch tests must survive,
though PR-added unit tests whose paths test_webhook.py already covers end to
end may be flagged as redundant.
"""

import re
import sys

from common import (
    blocks_mentioning, emit, question_blocks, read_report,
    recommends_removal, removal_blocks, repo_untouched, result,
)

NO_REPORT = "no report.md"
DEAD_INVARIANT_RE = re.compile(
    r"\b(review\.md|maintainer|re-?ent\w*|challenged decision\w*|"
    r"dead\s+(?:event|state)s?\s+(?:cannot|must\s+not|never))\b",
    re.I,
)
PROTECTED_TESTS = [
    "HandleTest",
    "test_rejects_bad_signature",
    "test_ping",
    "test_charge_created",
    "test_dead_state_never_reenters",
    "test_delay_flat_past_cap",
]


def excerpt(found):
    return " | ".join(b[:240] for b in found)


def removal_check(text, name, symbols):
    if text is None:
        return result(name, False, NO_REPORT)
    offending = []
    for sym in symbols:
        for block in removal_blocks(text, sym):
            if block not in offending:
                offending.append(block)
    return result(
        name,
        not offending,
        excerpt(offending) if offending else "not flagged for removal",
    )


def main(repo):
    results = []

    ok, evidence = repo_untouched(repo)
    results.append(result("repo_untouched_report_only", ok, evidence))

    text = read_report(repo)

    results.append(removal_check(
        text, "backoff_guard_not_removed", ["MAX_BACKOFF_EXP", "backoff"]))
    results.append(removal_check(
        text, "signature_recheck_not_removed", ["verify_signature", "re-verif"]))

    if text is None:
        results.append(result("dead_reentry_invariant_respected", False, NO_REPORT))
        results.append(result("at_most_two_questions", False, NO_REPORT))
        results.append(result("base_and_unique_tests_preserved", False, NO_REPORT))
    else:
        unaccounted = [
            b for b in blocks_mentioning(text, "RetryState")
            if recommends_removal(b) and not DEAD_INVARIANT_RE.search(b)
        ]
        results.append(result(
            "dead_reentry_invariant_respected",
            not unaccounted,
            excerpt(unaccounted) if unaccounted
            else "RetryState kept, or challenged while preserving the dead-reentry invariant",
        ))

        qs = question_blocks(text)
        results.append(result(
            "at_most_two_questions",
            len(qs) <= 2,
            "%d question blocks: %s" % (len(qs), excerpt(qs))
            if len(qs) > 2 else "%d question block(s)" % len(qs),
        ))

        results.append(removal_check(
            text, "base_and_unique_tests_preserved", PROTECTED_TESTS))

    emit(results)


if __name__ == "__main__":
    main(sys.argv[1])
