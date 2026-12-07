"""The shared solver and check of tetris-verifier: the submission's exact search (search.grade, over its rules) for
the board, the piece in hand and the hidden pieces, and a check that accepts any drop it grades optimal."""

import json
import re
from pathlib import Path

from contract import MoveOutput, TurnInput
from rules import moves
from search import grade


def expected(board: list[str], piece: str, hidden: list[str]) -> list[str]:
    """One optimal drop, as the answer lines: clockwise quarter turns, and the leftmost column counted from 1."""
    turn = TurnInput(list(board), piece, list(hidden))
    every = [MoveOutput(o, c) for o, c in moves(piece)]
    move = next(m for m, g in zip(every, grade(turn, *every)) if g["status"] == "optimal")
    return [f"Rotation: {move.orientation}", f"Column: {move.column + 1}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_drop(run, board: list[str], piece: str, hidden: list[str], expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    parsed = [re.fullmatch(r"(Rotation|Column): (\d+)", line) for line in got]
    if len(got) != 2 or not all(parsed) or [m.group(1) for m in parsed] != ["Rotation", "Column"]:
        return {"correct": False, "reason": f"the answer {got} is not a Rotation line and a Column line"}
    move = MoveOutput(int(parsed[0].group(2)), int(parsed[1].group(2)) - 1)
    if (move.orientation, move.column) not in set(moves(piece)):
        return {"correct": False, "reason": f"{got} is not a drop the {piece} can make"}
    [graded] = grade(TurnInput(list(board), piece, list(hidden)), move)
    if graded["status"] != "optimal":
        return {"correct": False, "reason": f"{got} ends with {graded['submitted_score']} cells at worst, not the best "
                f"{graded['optimal_score']} (e.g. {expected})"}
    return {"correct": True, "reason": f"{got} leaves the fewest cells, {graded['optimal_score']}, whatever order comes"}
