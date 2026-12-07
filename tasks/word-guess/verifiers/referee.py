"""The game replayed with the student's rules (rules.replay) against a case's attached word list, written as the skill's
answer lines."""

import json
import re
from pathlib import Path

from rules import replay
from contract import Status

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def expected_lines(case, answer, guesses):
    allowed = (CASES / case / "words.txt").read_text(encoding="utf-8").split()
    rows, solved, attempts = replay(answer, guesses, allowed)
    lines = [f"Guess {number}: {' '.join(mark.value for mark in pattern) if status is Status.SCORED else status.value}"
             for number, (status, pattern) in enumerate(rows, 1)]
    return [*lines, f"Solved: {'yes' if solved else 'no'}", f"Attempts: {attempts}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_game(run, case, answer, guesses):
    expected, got = expected_lines(case, answer, guesses), answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for number, want in enumerate(expected):
        given = got[number] if number < len(got) else None
        if given != want:
            return {"correct": False, "reason": f"answer line {number + 1} is {given!r}, expected {want!r}"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"extra answer lines {got[len(expected):]}"}
    return {"correct": True, "reason": "every guess, the result and the attempts are right"}
