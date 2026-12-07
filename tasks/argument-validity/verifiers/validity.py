"""Each argument's verdict, computed by the student's solver (logic.evaluate_argument), and the check of a run's answer.

An argument is (letters, premises, conclusion): letters maps each letter to the claim it stands for, and each premise
and the conclusion is (its English, its formula) as the skill translates it.
"""

import json
import re
from pathlib import Path

from contract import ArgumentInput, Proposition, Statement, Validity
from logic import evaluate_argument


def verdict(argument):
    """'valid' or 'invalid', a comma, then 'consistent' or 'inconsistent'."""
    letters, premises, conclusion = argument
    result = evaluate_argument(
        ArgumentInput(
            [Proposition(name, meaning) for name, meaning in letters.items()],
            [Statement(text, formula) for text, formula in premises],
            Statement(*conclusion),
        ),
        Path("."),
    )
    validity = "valid" if result.validity is Validity.VALID else "invalid"
    return f"{validity}, {'consistent' if result.premises_consistent else 'inconsistent'}"


def answer(arguments):
    """The lines of the skill's answer, one per argument in order."""
    return [f"{number}: {verdict(argument)}" for number, argument in enumerate(arguments, 1)]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    lines = [re.sub(r"\s+", " ", line) for line in lines]
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected)}"}
    for line, want in zip(lines, expected):
        if re.sub(r"\s*([:,])\s*", r"\1 ", line).strip() != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    return {"correct": True, "reason": "every argument's verdict is right"}
