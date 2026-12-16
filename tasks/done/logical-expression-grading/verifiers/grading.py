"""The five cases' shared solver (copied into tasks/logical-expression-grading/verifiers/grading.py): reads the quiz's
answer key (quiz_key.txt) and the quiz platform's export of the answers (responses.csv), grades one question's
answers with the student's logic.py (parse, truth_table, minimum_edits), and checks the final reply's answer."""

import csv
import json
import re
from pathlib import Path

from logic import assignments, minimum_edits, parse, truth_table

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def question(case, number):
    """(variables in order, the key's truth table) of question ``number`` in the case's quiz_key.txt."""
    text = (FILES / case / "quiz_key.txt").read_text(encoding="utf-8")
    block = re.search(rf"^Question {number}\b.*?(?=^Question \d|\Z)", text, re.M | re.S)[0]
    variables = re.findall(r"^\s+([A-Z]): ", block, re.M)
    key = re.search(r"^Answer key: (.+)$", block, re.M)[1].strip()
    return variables, truth_table(parse(key, variables), assignments(variables))


def solve(case, number):
    """One line per student, in the export's order: pass, fail with the fewest edits, or fail as unreadable."""
    variables, reference = question(case, number)
    lines = []
    with open(FILES / case / "responses.csv", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            answer = row[f"Q{number}"]
            edits = minimum_edits(answer, variables, reference)
            if edits is None:
                lines.append(f"{row['Student']}: fail, unreadable")
            elif edits == 0:
                lines.append(f"{row['Student']}: pass")
            else:
                lines.append(f"{row['Student']}: fail, {edits} edit{'s' if edits > 1 else ''}")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        wrong = next((f"{got!r} should be {want!r}" for got, want in zip(lines, expected) if got != want),
                     f"{len(lines)} lines, not {len(expected)}")
        return {"correct": False, "reason": f"the answer is {lines!r}, not {expected!r}: {wrong}"}
    return {"correct": True, "reason": "every student's grade is right"}
