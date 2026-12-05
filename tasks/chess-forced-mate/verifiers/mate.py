"""What every chess-forced-mate verifier checks: the final reply's last <answer> block holds "Mate in: N" and
"First moves: " with every first move that forces mate in N in alphabetical order, separated by ", ", or only
"Mate in: none", as SKILL.md states. Whitespace is ignored. The expected answer comes from solve, which follows
SKILL.md's rules on the case's position."""

import json
import re
from pathlib import Path

import chess


def solve(fen, most):
    """{"mate_in": the fewest attacker moves, up to most, that force mate from the position, or None, "first_moves":
    every first move that forces it, in alphabetical order}."""
    proven = {}

    def mates(board, n):
        """Whether the side to move mates on its nth move or earlier against every defense."""
        key = (board.epd(), n)
        if key not in proven:
            proven[key] = any(mates_with(board, move, n) for move in list(board.legal_moves))
        return proven[key]

    def mates_with(board, move, n):
        """Whether the side to move mates on its nth move or earlier against every defense, starting with move."""
        if n == 1 and not board.gives_check(move):
            return False
        board.push(move)
        won = board.is_checkmate() or (
            n > 1 and not board.is_stalemate() and not board.is_insufficient_material() and all(mates_after(board, defense, n - 1) for defense in list(board.legal_moves))
        )
        board.pop()
        return won

    def mates_after(board, defense, n):
        board.push(defense)
        won = mates(board, n)
        board.pop()
        return won

    board = chess.Board(fen)
    if not board.is_valid():
        raise ValueError(f"{fen} is not a legal position: {board.status()!r}")
    for n in range(1, most + 1):
        firsts = sorted(move.uci() for move in list(board.legal_moves) if mates_with(board, move, n))
        if firsts:
            return {"mate_in": n, "first_moves": firsts}
    return {"mate_in": None, "first_moves": []}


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
