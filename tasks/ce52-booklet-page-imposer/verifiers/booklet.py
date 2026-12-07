"""What every ce52-booklet-page-imposer verifier checks: the final reply's last <answer> block holds a "Sheet N front:
L R" and a "Sheet N back: L R" line for each sheet, outside sheet first, each page by its number in the person's
document or "blank", as SKILL.md states. padded_pages and expected_sheets are the student's solver
(submissions/ce52-booklet-page-imposer/verifier/checks.py)."""

import json
import re
from collections import deque
from pathlib import Path

from pypdf import PdfReader

BLANK = "__BLANK__"
CASES = Path(__file__).resolve().parent.parent / "use-cases"


def padded_pages(task):
    pages = list(task["pages"])
    while len(pages) % 4:
        pages.append(BLANK)
    return pages


def expected_sheets(task):
    # Peel actual labels from the opposite ends, outside sheet first. The tool
    # only pads and counts; this is the only fold rule in the shipped code. Tests
    # check it against handwritten plans and a separate arithmetic version.
    remaining = deque(padded_pages(task))
    sheets = []
    while remaining:
        left_front = remaining.pop()
        right_front = remaining.popleft()
        left_back = remaining.popleft()
        right_back = remaining.pop()
        sheets.append(
            {
                "sheet": len(sheets) + 1,
                "front_left": left_front,
                "front_right": right_front,
                "back_left": left_back,
                "back_right": right_back,
            }
        )
    return sheets


def pdf_pages(path):
    """How many pages a PDF has."""
    return len(PdfReader(path).pages)


def answer(pages):
    """EXPECTED: the answer's lines for the booklet's pages in reading order, each a page number or BLANK."""
    def name(page):
        return "blank" if page == BLANK else str(page)

    lines = []
    for sheet in expected_sheets({"pages": pages}):
        lines.append(f"Sheet {sheet['sheet']} front: {name(sheet['front_left'])} {name(sheet['front_right'])}")
        lines.append(f"Sheet {sheet['sheet']} back: {name(sheet['back_left'])} {name(sheet['back_right'])}")
    return lines


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, pages):
    """Whether the answer's lines are exactly the booklet's sheets, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(pages)
    got = [" ".join(line.split()) for line in lines]
    for have, need in zip(got, want):
        if have != need:
            return {"correct": False, "reason": f"the answer says {have!r} where it should say {need!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(want)}, one front and one back per sheet"}
    return {"correct": True, "reason": f"all {len(want) // 2} sheets are laid out right"}
