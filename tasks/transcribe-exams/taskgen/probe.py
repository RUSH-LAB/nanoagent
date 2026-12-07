"""Checks that pypdf's text of the bundled exam has every student anchor on the question's pages. Run from the repo root
with: uv run --with pypdf python tasks/transcribe-exams/taskgen/probe.py"""

import re
import sys

from pypdf import PdfReader

sys.path.insert(0, "submissions/transcribe-exams")
from contract import QUESTION_PAGES  # noqa: E402
from verifier.transcribe import PROMPT_ANCHORS, SUBQUESTION_ANCHORS  # noqa: E402


def words(value):
    return " " + " ".join(re.findall(r"\w+", value.casefold())) + " "


pages = [page.extract_text() for page in PdfReader("submissions/transcribe-exams/src/plugin/data/algtwo-82026-exam.pdf").pages]
print(len(pages), "pages")
for number, anchor in enumerate(PROMPT_ANCHORS, 1):
    text = words(" ".join(pages[p - 1] for p in QUESTION_PAGES[str(number)]))
    missing = [a for a in (anchor, *SUBQUESTION_ANCHORS.get(str(number), ())) if words(a) not in text]
    if missing:
        print(number, "missing", missing)
for p in (22, 23, 24, 25, 26, 27, 28):
    print(p, repr(pages[p - 1][:150]))
