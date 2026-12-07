"""Whether the pattern in the final reply's answer allows exactly the strings the target allows, decided on every
string by the student's engine (engine.py): its dialect, its whole-string automata and their shortest difference."""

import json
import re
from pathlib import Path

from engine import MAX_LENGTH, DialectError, TooComplex, compile_pattern, difference, matches


def verdict(pattern, target):
    shown = f"'Pattern: {pattern}'"
    if len(pattern) > MAX_LENGTH:
        return {"correct": False, "reason": f"{shown} is {len(pattern)} characters long; at most {MAX_LENGTH}"}
    try:
        machine = compile_pattern(pattern)
    except (DialectError, TooComplex) as error:
        return {"correct": False, "reason": f"{shown} is outside the dialect: {error}"}
    wanted = compile_pattern(target)
    try:
        different = difference(machine, wanted)
    except TooComplex as error:
        return {"correct": False, "reason": f"{shown} cannot be compared: {error}"}
    if different is not None:
        if matches(machine, different):
            return {"correct": False, "reason": f"{shown} allows {different!r}, which the format does not"}
        return {"correct": False, "reason": f"{shown} rejects {different!r}, which the format allows"}
    return {"correct": True, "reason": "allows exactly the strings the format allows"}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_pattern(run, target):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if len(lines) != 1 or not lines[0].startswith("Pattern: "):
        return {"correct": False, "reason": f"the answer is {lines}, not one 'Pattern: ' line"}
    return verdict(lines[0].removeprefix("Pattern: "), target)
