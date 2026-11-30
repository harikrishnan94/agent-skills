"""Shared runner for the proof_*.py scripts of the humanize evals.

A proof builds one fixture repository per case, edits it, runs the grader and compares the set of
failing assertions with the set written down for the case. It prints one line per case and a
final count, and exits 1 if any case grades differently from what is written down.

A case is a dict:
  name     printed, and the name of the folder under the out-dir
  start    "head" (the fixture as built) or "golden" (the golden files copied over it)
  edits    [(path, old, new), ...]; `old` must occur exactly once in the file at that point
  files    {path: text} written as new files after the edits
  transform  a function of the repo path, run after the edits and files (a rename across files)
  commit   True to commit the working tree before grading
  expect   the set of assertion names that must fail ({} for a clean pass)
  gap      None for an edit the grader must grade correctly; for an edit it grades wrongly, a note
           on the grade it should get. `expect` is then the grade it really gets, pinned so that a
           change to the grader that closes or widens the gap shows up.
"""
import json
import pathlib
import shutil
import subprocess
import sys

MARK = ".humanize-proof-out"


def fresh_out_dir(arg):
    out = pathlib.Path(arg).resolve()
    if out.exists():
        if any(out.iterdir()) and not (out / MARK).exists():
            sys.exit("%s exists, is not empty and is not a proof output folder; give a new path" % out)
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / MARK).write_text("made by a proof script; safe to delete\n")
    return out


def run_cases(cases, setup, grader, golden, out):
    bad, lines = 0, []
    for case in cases:
        repo = out / case["name"] / "repo"
        subprocess.run(["bash", str(setup), str(repo)], check=True)
        if case.get("start") == "golden":
            shutil.copytree(golden, repo, dirs_exist_ok=True)
        for path, old, new in case.get("edits", []):
            f = repo / path
            text = f.read_text()
            assert text.count(old) == 1, (case["name"], path, text.count(old), old[:60])
            f.write_text(text.replace(old, new))
        for path, text in case.get("files", {}).items():
            (repo / path).write_text(text)
        if case.get("transform"):
            case["transform"](repo)
        if case.get("commit"):
            subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "Clean up the comments"], check=True)
        p = subprocess.run([sys.executable, str(grader), str(repo)], capture_output=True, text=True)
        (out / (case["name"] + ".json")).write_text(p.stdout)
        got = {r["text"] for r in json.loads(p.stdout) if not r["passed"]}
        expected = set(case["expect"])
        ok = got == expected and p.returncode == (1 if expected else 0)
        bad += not ok
        gap = case.get("gap")
        if gap:
            verdict = ("KNOWN GAP, graded wrongly as pinned; " if ok
                       else "GAP MOVED, pinned: %s; " % (", ".join(sorted(expected)) or "none")) + gap
        else:
            verdict = "as expected" if ok else "MISMATCH, expected: " + (", ".join(sorted(expected)) or "none")
        lines.append("%-40s exit %d  fails: %-60s %s" % (
            case["name"], p.returncode, ", ".join(sorted(got)) or "none", verdict))
    gaps = sum(1 for c in cases if c.get("gap"))
    summary = "\n".join(lines) + "\n%d cases graded correctly as required, %d known gaps pinned, %d mismatches\n" % (
        len(cases) - gaps, gaps, bad)
    (out / "summary.txt").write_text(summary)
    print(summary, end="")
    return 1 if bad else 0
