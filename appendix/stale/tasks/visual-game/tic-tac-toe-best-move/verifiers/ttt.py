"""What every tic-tac-toe-best-move verifier checks: the final reply's last <answer> block is one "Move: <cell>" line
naming the best move for the player to move, as SKILL.md states. Best moves come from searching the whole game, the
student's rule (submissions/tic-tac-toe-best-move/src/plugin/tools_dev/make_boards.py, value and best_moves): a
win is better the sooner it comes, then a draw, then a loss the later it comes."""

import json
import re
from functools import cache
from pathlib import Path


def lines(size):
    """Every winning line: each row, each column and both diagonals, size cells long."""
    rows = [tuple(y * size + x for x in range(size)) for y in range(size)]
    columns = [tuple(y * size + x for y in range(size)) for x in range(size)]
    return rows + columns + [tuple(i * size + i for i in range(size)), tuple(i * size + size - 1 - i for i in range(size))]


def size_of(board):
    return {9: 3, 16: 4}[len(board)]


def winner(board):
    for line in lines(size_of(board)):
        if board[line[0]] != "." and all(board[i] == board[line[0]] for i in line):
            return board[line[0]]
    return None


def to_move(board):
    return "X" if board.count("X") == board.count("O") else "O"


def empties(board):
    return [i for i, char in enumerate(board) if char == "."]


def move_value(board, cell):
    """The move's value for the player making it: a win scores the empty cells left before it (sooner is more), a
    loss the negative of the opponent's, a draw 0."""
    after = board[:cell] + to_move(board) + board[cell + 1:]
    return len(empties(board)) if winner(after) else -value(after) if empties(after) else 0


@cache
def value(board):
    return max((move_value(board, cell) for cell in empties(board)), default=0)


def name(board, cell):
    """The cell's name: its column letter from the left, then its row number from the bottom."""
    size = size_of(board)
    return "abcd"[cell % size] + str(size - cell // size)


def best_moves(rows):
    """Every best move on the board given as its rows from the top, X, O or '.'."""
    board = "".join(rows)
    top = value(board)
    return sorted(name(board, cell) for cell in empties(board) if move_value(board, cell) == top)


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def answer(rows):
    """EXPECTED: the "Move: <cell>" line of the board's one best move (every case's board has exactly one)."""
    best = best_moves(rows)
    assert len(best) == 1, best
    return [f"Move: {best[0]}"]


def check_answer(run, expected):
    """Whether the answer is one "Move: <cell>" line naming the best move."""
    found_lines = answer_lines(run)
    if found_lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    found = re.fullmatch(r"move:\s*([a-d][1-4])", found_lines[0].casefold()) if len(found_lines) == 1 else None
    if not found:
        return {"correct": False, "reason": f"the answer should be one line like {expected[0]!r}, not {found_lines!r}"}
    want = expected[0].split()[-1]
    if found.group(1) != want:
        return {"correct": False, "reason": f"{found.group(1)} is not the best move; {want} is"}
    return {"correct": True, "reason": f"{want} is the best move"}
