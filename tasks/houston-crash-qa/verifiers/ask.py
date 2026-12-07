"""A case's answer line, computed by the student's crashes._answer over the case's crash export, and the check of a
run's answer."""

import json
import re
from pathlib import Path

import crashes
from contract import AnswerKind, Question

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def answer(case, name, question):
    """The answer line as the skill writes it: a number (rounded to 2 decimals), or every tied value, sorted, joined by
    ", "."""
    crashes.load(FILES / case / name)
    key = crashes._answer(Question[question])
    if key.kind is AnswerKind.CATEGORY:
        return [", ".join(key.accepted)]
    number = round(key.number, 2)
    return [str(int(number)) if number == int(number) else str(number)]


def answer_text(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return found[-1].strip() if found else None


def check_answer(run, expected):
    (expected,) = expected
    got = answer_text(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    try:
        right = float(got) == float(expected)
    except ValueError:
        values = {value.strip().lower() for value in got.split(",")}
        right = values == {value.lower() for value in expected.split(", ")}
    if not right:
        return {"correct": False, "reason": f"got {got!r}, expected {expected}"}
    return {"correct": True, "reason": f"the answer is {expected}"}
