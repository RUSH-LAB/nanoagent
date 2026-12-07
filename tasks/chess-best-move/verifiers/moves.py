"""The shared solver and check of chess-best-move: the position (castling and en passant rights removed) and its one
mating move, by the submission's search, as the skill's answer line."""

import json
import re
from pathlib import Path

from mates import best_moves, position, without_rights


def expected(fen: str, first: str) -> list[str]:
    found = best_moves(without_rights(position(fen, first)))
    if found is None or found[0] != 1 or len(found[1]) != 1:
        raise ValueError(f"{fen} after {first} is not a mate in one with a single mating move: {found}")
    return [f"Move: {found[1][0]}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_move(run, expected_lines: list[str]) -> dict:
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if lines != expected_lines:
        return {"correct": False, "reason": f"the answer is {lines}, not {expected_lines}"}
    return {"correct": True, "reason": "the mating move"}
