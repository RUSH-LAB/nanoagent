"""What every mate-in-n verifier shares: the student's move generator and forced-mate search (chess_rules.py) over
the position the prompt gives, every key that forces mate within n, and the reply's Keys line checked."""

import json
import re
from pathlib import Path

from chess_rules import forces_mate, legal_moves, parse_fen, uci


def answer(fen, n):
    position = parse_fen(fen)
    keys = sorted(uci(move) for move in legal_moves(position) if forces_mate(position, move, n))
    return [f"Keys: {', '.join(keys) or 'none'}"]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
    return {"correct": True, "reason": f"the answer is {expected[0]}"}
