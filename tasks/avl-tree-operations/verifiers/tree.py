"""What every avl-tree-operations verifier checks: the final reply's last <answer> block holds exactly "Root: ...",
"Rotations: ..." and one "key: left L, right R" line per node in increasing key order, as SKILL.md states."""

import json
import re
from pathlib import Path


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, each with its whitespace
    runs collapsed to one space; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return [" ".join(line.split()) for line in blocks[-1].splitlines() if line.strip()]


def check_tree(run, expected):
    """Whether the answer's lines are exactly the expected lines."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, (got, wanted) in enumerate(zip(lines, expected), 1):
        if got != wanted:
            return {"correct": False, "reason": f"answer line {index} is {got!r}, not {wanted!r}"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "the root, the rotation count and every node are right"}
