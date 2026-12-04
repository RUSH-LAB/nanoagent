"""What every chess-forced-mate verifier checks: the final reply's last <answer> block holds "Mate in: N" and
"First move: <coordinates>", the move one of those that force mate in N, or only "Mate in: none", as SKILL.md states."""

import json
import re
from pathlib import Path


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()]


def check_mate(run, expected):
    """Whether the answer is expected["mate_in"] (None for none) and one of expected["first_moves"]."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if expected["mate_in"] is None:
        if lines != ["Mate in: none"]:
            return {"correct": False, "reason": f"the answer is {lines}, not ['Mate in: none']"}
        return {"correct": True, "reason": "there is no forced mate within the moves searched"}
    if len(lines) != 2 or lines[0] != f"Mate in: {expected['mate_in']}":
        return {"correct": False, "reason": f"the answer is {lines}, not 'Mate in: {expected['mate_in']}' and a first move"}
    moves = [f"First move: {move}" for move in expected["first_moves"]]
    if lines[1] not in moves:
        return {"correct": False, "reason": f"{lines[1]!r} is not one of {moves}"}
    return {"correct": True, "reason": "the fewest moves and the first move are right"}
