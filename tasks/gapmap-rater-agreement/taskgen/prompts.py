"""Writes gapmap-rater-agreement's use cases and verifiers. Run from the repo root after gen.py."""

import json
from pathlib import Path

TASK = Path("tasks/gapmap-rater-agreement")
CASES = {
    "001": (["novel", "not_novel"], ["R1", "R2", "R3"],
            "We had three people rate the first batch of research gaps GapMap proposed, just novel or not_novel this "
            "round. Ratings are in ratings.csv. How well do they agree? I need Fleiss' kappa for the write-up."),
    "002": (["novel", "partly_novel", "not_novel"], ["R1", "R2", "R3"],
            "Can you compute inter-rater agreement on ratings.csv? Only count R1, R2 and R3. R4 joined late and "
            "isn't part of the reliability check. Labels were novel, partly_novel and not_novel."),
    "003": (["novel", "partly_novel", "not_novel"], ["R1", "R2", "R3", "R4"],
            "Fleiss' kappa across all four raters please (ratings.csv). Some people skipped gaps, a blank means they "
            "didn't rate it. Codebook: novel, partly_novel, not_novel."),
    "004": (["novel", "not_novel"], ["R1", "R2", "R3"],
            "Sanity check batch: we seeded these gaps with combinations that are obviously already studied, plus a "
            "couple of real candidates. Three raters, novel or not_novel, ratings in ratings.csv. What's Fleiss' "
            "kappa, and which gaps have a clear majority?"),
    "005": (["novel", "partly_novel", "not_novel"], ["R2", "R5"],
            "My co-author wants to know how much R2 and R5 agree with each other on the pilot gap ratings "
            "(ratings.csv, labels novel, partly_novel, not_novel). Could you work out kappa for just the two of "
            "them? The other columns are from the earlier round."),
}
VERIFIER = '''"""Use case {case} of gapmap-rater-agreement: agreement among {raters} on its ratings.csv."""

from sheet import answer, check_answer

LABELS = {labels}  # the study's labels, in codebook order
RATERS = {selected}  # the raters the prompt counts
EXPECTED = answer("{case}", LABELS, RATERS)


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (labels, raters, prompt) in CASES.items():
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py",
            "files": {"ratings.csv": f"use-cases/files/{case}/ratings.csv"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    code = VERIFIER.format(case=case, raters=", ".join(raters), labels=json.dumps(labels), selected=json.dumps(raters))
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(code, encoding="utf-8")
