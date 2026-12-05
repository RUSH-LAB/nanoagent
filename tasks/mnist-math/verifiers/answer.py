"""What every mnist-math verifier checks: the final reply's last <answer> block holds exactly the lines
"Number 1: N", "Number 2: N", ... and "Result: ...", in that order, as SKILL.md states; and those lines, worked out from
the digits each image was drawn from, which no file states."""

import json
import math
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path


def solve(operation, digits):
    """The expected lines, {label: value}, for operation on the images whose cells hold digits, one string per image in
    the order the prompt names them, by SKILL.md's arithmetic."""
    numbers = [int(cells) for cells in digits]
    if operation == "add":
        result = str(sum(numbers))
    elif operation == "subtract":
        result = str(numbers[0] - sum(numbers[1:]))
    elif operation == "multiply":
        result = str(math.prod(numbers))
    elif operation == "divide":
        result = "undefined" if numbers[1] == 0 else f"{numbers[0] // numbers[1]} remainder {numbers[0] % numbers[1]}"
    elif operation == "average":
        result = str((Decimal(sum(numbers)) / len(numbers)).quantize(Decimal("0.01"), ROUND_HALF_UP))
    else:
        raise ValueError(f"unknown operation {operation!r}")
    return {f"Number {position}": str(number) for position, number in enumerate(numbers, 1)} | {"Result": result}


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()]


def check_answer(run, expected):
    """Whether the answer is expected's lines, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    wanted = [f"{label}: {value}" for label, value in expected.items()]
    for got, want in zip(lines, wanted):
        if got != want:
            return {"correct": False, "reason": f"the answer has {got!r} where {want!r} belongs"}
    if len(lines) != len(wanted):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(wanted)}: {lines}"}
    return {"correct": True, "reason": "every number and the result are right"}
