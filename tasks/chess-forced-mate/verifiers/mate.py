"""What every chess-forced-mate verifier checks: the final reply's last <answer> block holds "Mate in: N" and
"First moves: " with every first move that forces mate in N in alphabetical order, separated by ", ", or only
"Mate in: none", as SKILL.md states. Whitespace is ignored."""

import json
import re
from pathlib import Path


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, with all whitespace removed;
    None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return ["".join(line.split()) for line in blocks[-1].splitlines() if line.strip()]


def check_mate(run, expected):
    """Whether the answer is expected["mate_in"] (None for none) with exactly expected["first_moves"], in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if expected["mate_in"] is None:
        wanted = ["Matein:none"]
    else:
        wanted = [f"Matein:{expected['mate_in']}", "Firstmoves:" + ",".join(expected["first_moves"])]
    for index, (got, want) in enumerate(zip(lines, wanted), 1):
        if got != want:
            return {"correct": False, "reason": f"answer line {index} is {got!r} (whitespace removed), not {want!r}"}
    if len(lines) != len(wanted):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(wanted)}"}
    return {"correct": True, "reason": "the fewest moves and every first move are right"}
