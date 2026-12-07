"""Writes pt-policy-revision's feedback files for cases 001, 004 and 005 (rows the old prompts listed), their prompts, and
all five verifiers. Case 003 keeps its old prompt and 002 its feedback.csv; 005's listed rows move to a feedback.csv. Run from the repo root."""

import csv
import json
import sys
from pathlib import Path

TASK = Path("tasks/pt-policy-revision")
sys.path.insert(0, str(TASK / "verifiers"))
from policy import answer, feedback_csv  # noqa: E402

HEADER = ["id", "strength", "correct", "decided_at", "resolved_at", "split"]
NEW_FILES = {
    "001": [("a1", 10, "true", "2026-09-01", "2026-09-02", "calibration"), ("b2", 20, "false", "2026-09-02", "2026-09-03", "calibration"),
            ("c3", 50, "false", "2026-09-03", "2026-09-04", "calibration"), ("d4", 55, "true", "2026-09-04", "2026-09-05", "calibration"),
            ("e5", 58, "true", "2026-09-05", "2026-09-06", "calibration"), ("f6", 62, "true", "2026-09-06", "2026-09-07", "calibration"),
            ("g7", 85, "false", "2026-09-07", "2026-09-08", "calibration"), ("h8", 90, "true", "2026-09-08", "2026-09-09", "calibration"),
            ("i9", 5, "true", "2026-09-09", "2026-09-10", "holdout"), ("j10", 95, "false", "2026-09-30", "2026-10-05", "calibration")],
    "004": [("p1", 80, "true", "2026-11-20", "2026-11-28", "calibration"), ("p2", 60, "false", "2026-11-21", "2026-11-29", "calibration"),
            ("p3", 90, "true", "2026-11-01", "2026-11-02", "holdout")],
    "005": [("t2", 70, "true", "2026-03-01", "2026-03-05T16:00:00Z", "calibration"),
            ("t10", 60, "false", "2026-03-01", "2026-03-05T16:00:00Z", "calibration"),
            ("t9", 70, "false", "2026-03-02", "2026-03-05T16:00:01Z", "calibration"),
            ("t11", 85, "true", "2026-03-02", "2026-03-04T10:00:00Z", "calibration"),
            ("t3", 72, "true", "2026-03-03", "2026-03-04T11:00:00Z", "calibration"),
            ("t1", 40, "false", "2026-03-03", "2026-03-04T12:00:00Z", "holdout")],
    "003": [("x1", 45, "true", "2026-05-01T09:00:00Z", "2026-05-02T09:00:00Z", "calibration"),
            ("x2", 55, "false", "2026-05-01T09:00:00Z", "2026-05-02T09:00:00Z", "calibration"),
            ("x3", 65, "true", "2026-05-02T09:00:00Z", "2026-05-03T09:00:00Z", "calibration"),
            ("x4", 75, "true", "2026-05-02T09:00:00Z", "2026-05-03T09:00:00Z", "calibration")],
}
# The team works in UTC, so the prompts say times in UTC, in words.
NEW_PROMPTS = {
    "001": "Need to revisit our signal confidence threshold. The feedback export so far is attached. Revising as of "
           "midnight UTC on October 1. Candidates are 0, 40, 70, 100 and 101, and we're at 70 now. What should it be?",
    "002": "July's forecast feedback export is attached. Revise the threshold as of midnight UTC on July 31. Candidates "
           "are 50, 60, 65, 70, 75, 80 and 101, and we currently run at 65. Show me the cost of each candidate too.",
    "003": "Quick one. Only four calibration results so far, export attached, all resolved before the cutoff, which is "
           "midnight UTC on May 10. Candidate thresholds 40, 50, 70, 90 and 101. Current one is 90. I suspect a couple "
           "of candidates come out even, so which do we go with?",
    "004": "hey, can you rerun the threshold revision as of midnight UTC on november 25? feedback export attached. "
           "candidates 55, 60, 70 and 101, currently 60.",
    "005": "Hi! I'm doing the March revision of our confidence threshold and want a second pair of eyes. The cutoff is "
           "4pm UTC on March 5 sharp, and the feedback export is attached. Candidates are 60, 70, 80 and 101, and we're "
           "on 80 at the moment. Which threshold wins, what does each cost, and which rows did you actually count?",
}
# case: (rows source, cutoff, candidates, current)
CASES = {
    "001": ("csv", "2026-10-01T00:00:00Z", [0, 40, 70, 100, 101], 70, "a row resolved after the cutoff and a holdout row are left out."),
    "002": ("csv", "2026-07-31T00:00:00Z", [50, 60, 65, 70, 75, 80, 101], 65, "a month of feedback in a file."),
    "003": ("csv", "2026-05-10T00:00:00Z", [40, 50, 70, 90, 101], 90, "40 and 70 tie, and 70 is nearer the current 90."),
    "004": ("csv", "2026-11-25T00:00:00Z", [55, 60, 70, 101], 60, "nothing has matured, so every candidate costs 0 and 60 stays."),
    "005": ("csv", "2026-03-05T16:00:00Z", [60, 70, 80, 101], 80, "rows resolved exactly at the cutoff count, ids sort as text."),
}
VERIFIER_CSV = '''"""Use case {case} of pt-policy-revision: {what}"""

from policy import answer, check_answer, feedback_csv

# The cutoff, candidates and current threshold as the prompt states them; the rows are the feedback.csv of the case.
EXPECTED = answer(feedback_csv("{case}"), {cutoff!r}, {candidates!r}, {current!r})


def check(run):
    return check_answer(run, EXPECTED)
'''
VERIFIER_ROWS = '''"""Use case {case} of pt-policy-revision: {what}"""

from policy import answer, check_answer, row

# The rows, cutoff, candidates and current threshold as the prompt lists them.
FEEDBACK = [
{rows}
]
EXPECTED = answer(FEEDBACK, {cutoff!r}, {candidates!r}, {current!r})


def check(run):
    return check_answer(run, EXPECTED)
'''

for case in NEW_PROMPTS:
    rows = NEW_FILES.get(case)
    if rows is None:
        body = {"prompt": NEW_PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py",
                "files": {"feedback.csv": f"use-cases/files/{case}/feedback.csv"}}
        (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
        continue
    (TASK / "use-cases" / "files" / case).mkdir(parents=True, exist_ok=True)
    with (TASK / "use-cases" / "files" / case / "feedback.csv").open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(HEADER)
        out.writerows([i, s, c, d if "T" in d else f"{d}T00:00:00Z", r if "T" in r else f"{r}T00:00:00Z", split]
                      for i, s, c, d, r, split in rows)
    body = {"prompt": NEW_PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py",
            "files": {"feedback.csv": f"use-cases/files/{case}/feedback.csv"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")

for case, (source, cutoff, candidates, current, what) in CASES.items():
    if source == "csv":
        text = VERIFIER_CSV.format(case=case, what=what, cutoff=cutoff, candidates=candidates, current=current)
        feedback = feedback_csv(case)
    else:
        rows = "\n".join(f"    row({r['id']!r}, {r['strength']}, {r['correct']}, {r['resolved_at']!r}, {r['split']!r})," for r in source)
        text = VERIFIER_ROWS.format(case=case, what=what, rows=rows, cutoff=cutoff, candidates=candidates, current=current)
        feedback = source
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(text.replace("'", '"'), encoding="utf-8")
    print(case, answer(feedback, cutoff, candidates, current))
