"""Writes transcribe-exams' five cases (the exam PDF, use cases, verifiers) and prints each case's complete questions.
Run from the repo root."""

import json
import shutil
import sys
from pathlib import Path

TASK = Path("tasks/transcribe-exams")
sys.path.insert(0, str(TASK / "verifiers"))
from exam import expected_file  # noqa: E402

PDF = Path("submissions/transcribe-exams/src/plugin/data/algtwo-82026-exam.pdf")
NAME = "Algebra II Regents August 2026.pdf"
# case: (first page, last page, what it tests, prompt)
CASES = {
    "001": (20, 24, "the last three questions, 36 running from page 22 onto 23, then blank and scrap pages",
            "I've attached the August 2026 Algebra II Regents. Could you transcribe the complete questions on pages "
            "20 through 24 into questions.json? I need each question's text, its separate parts and which pages it's "
            "on, for our question bank."),
    "002": (23, 27, "no complete question: 36 starts on page 22, before the range",
            "pages 23 to 27 of the attached Regents, complete questions only, into questions.json please"),
    "003": (1, 5, "the cover page, then multiple-choice questions whose choices are not subquestions",
            "Hi! I'm a tutor building flashcards from the August 2026 Algebra II Regents, which I've attached. Can "
            "you go through pages 1 to 5 and transcribe every complete question into questions.json?"),
    "004": (12, 16, "one constructed-response question a page",
            "Our department is splitting the August Algebra II Regents into five-page chunks for review packets, and "
            "mine is pages 12 to 16. Can you transcribe the questions that are fully in my chunk into questions.json? "
            "The exam is attached."),
    "005": (18, 22, "36 starts on the last page but continues past it, so it is left out",
            "Can you pull the complete questions from pages 18 to 22 of the attached exam into questions.json? It's "
            "for a quiz on the end of the test."),
}
VERIFIER = '''"""Use case {case} of transcribe-exams: pages {start} to {end}, {what}."""

from exam import check_file, expected_file

# The page range as the prompt states it.
EXPECTED = expected_file({start}, {end})


def check(run):
    return check_file(run, EXPECTED)
'''

for case, (start, end, what, prompt) in CASES.items():
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(PDF, folder / NAME)
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {NAME: f"use-cases/files/{case}/{NAME}"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, start=start, end=end, what=what),
                                                            encoding="utf-8")
    print(case, sorted(json.loads(expected_file(start, end)["questions.json"])["questions"], key=int))
