"""What every chess-app-move verifier checks, as SKILL.md states: the final reply's last <answer> block is "Move: "
and the best move in SAN at the moment of the game the person asks about. The expected move comes from best_move,
which asks Stockfish 11, the engine env/ builds, as SKILL.md says, in the case's own PGN file."""

import json
import re
import sys
from pathlib import Path

import chess
import chess.engine
import chess.pgn

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
STOCKFISH = Path(sys.executable).parent / "stockfish"


def best_move(path, game, move, side, played):
    """The answer's lines: "Move: " and Stockfish's best move, in SAN, before side's (chess.WHITE or chess.BLACK)
    move number move in the main line of the game-th game (from 0) of the PGN file at path, in use-cases/files/;
    played is the move the person says they played there, which the game must hold. Stockfish searches with one
    thread, a 16 MB hash and a new game, to depth 20."""
    with open(FILES / path, encoding="utf-8") as handle:
        for _ in range(game):
            chess.pgn.skip_game(handle)
        record = chess.pgn.read_game(handle)
    board, moves = record.board(), list(record.mainline_moves())
    start = board.ply()
    while (board.fullmove_number, board.turn) != (move, side):
        board.push(moves[board.ply() - start])
    if (actual := board.san(moves[board.ply() - start])) != played:
        raise ValueError(f"{path}: the game has {actual} at that moment, not {played}")
    with chess.engine.SimpleEngine.popen_uci(str(STOCKFISH)) as engine:
        engine.configure({"Threads": 1, "Hash": 16})
        best = engine.play(board, chess.engine.Limit(depth=20), game=object()).move
    return [f"Move: {board.san(best)}"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, with all whitespace removed;
    None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return ["".join(line.split()) for line in blocks[-1].splitlines() if line.strip()]


def check_move(run, expected):
    """Whether the answer is the expected line, "Move: " and the move in SAN, whitespace ignored."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    wanted = ["".join(line.split()) for line in expected]
    if lines != wanted:
        return {"correct": False, "reason": f"the answer is {lines!r} (whitespace removed), not {wanted!r}"}
    return {"correct": True, "reason": f"the answer names the best move, {expected[0].removeprefix('Move: ')}"}
