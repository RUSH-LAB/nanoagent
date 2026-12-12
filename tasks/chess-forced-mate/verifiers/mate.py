"""What every chess-forced-mate verifier checks: the final reply's last <answer> block holds "Mate in: N" and
"First moves: " with every first move that forces mate in N in alphabetical order, separated by ", ", or only
"Mate in: none", as SKILL.md states. Whitespace is ignored. The expected answer comes from solve, which asks
Stockfish 11, the engine env/ builds, for the mate distance of every legal first move, as SKILL.md says."""

import json
import re
import sys
from pathlib import Path

import chess
import chess.engine

STOCKFISH = Path(sys.executable).parent / "stockfish"
DEPTH = 18


def solve(fen, most):
    """The answer's lines: "Mate in: N", the fewest attacker moves, up to most, in which Stockfish finds a forced mate
    from the position, and "First moves: " with every first move that forces it, in alphabetical order; or only
    "Mate in: none". Each first move is searched alone, to depth DEPTH, with one thread, a 16 MB hash and a new game."""
    board = chess.Board(fen)
    if not board.is_valid():
        raise ValueError(f"{fen} is not a legal position: {board.status()!r}")
    distances = {}
    with chess.engine.SimpleEngine.popen_uci(str(STOCKFISH)) as engine:
        engine.configure({"Threads": 1, "Hash": 16})
        for move in board.legal_moves:
            score = engine.analyse(board, chess.engine.Limit(depth=DEPTH), root_moves=[move], game=move)["score"].relative
            if score.is_mate() and 0 < score.mate() <= most:
                distances[move.uci()] = score.mate()
    if not distances:
        return ["Mate in: none"]
    fewest = min(distances.values())
    return [f"Mate in: {fewest}", "First moves: " + ", ".join(sorted(move for move, distance in distances.items() if distance == fewest))]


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
    """Whether the answer is the expected lines, whitespace ignored."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    wanted = ["".join(line.split()) for line in expected]
    for index, (got, want) in enumerate(zip(lines, wanted), 1):
        if got != want:
            return {"correct": False, "reason": f"answer line {index} is {got!r} (whitespace removed), not {want!r}"}
    if len(lines) != len(wanted):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(wanted)}"}
    return {"correct": True, "reason": "the fewest moves and every first move are right"}
