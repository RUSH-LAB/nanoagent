"""What every chess-app-move verifier checks, as SKILL.md states: the final reply's last <answer> block is "Move: "
and the move SKILL.md's rules choose, and the app's session was changed only by clicks, which played exactly that
move. The expected move comes from best_move, which follows SKILL.md's rules on the case's
starting position."""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import chess

TASK = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("chess_app", TASK / "skill/chess-app/tools/chess_app.py")
app = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(app)

VALUES = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9}


def starting_position(session):
    """The board the session starts from, after checking that it follows SKILL.md's reading of the screen: castling
    rights exactly where a king and rook stand on their starting squares, and en passant exactly when the
    highlighted last move is a pawn's two-square advance."""
    board = chess.Board(session["fen"])
    if not board.is_valid():
        raise ValueError(f"{session['fen']} is not a legal position: {board.status()!r}")
    rights = chess.Board(session["fen"])
    rights.castling_rights = chess.BB_EMPTY
    rights.set_castling_fen("KQkq")
    rights.castling_rights = rights.clean_castling_rights()
    if rights.castling_rights != board.castling_rights:
        raise ValueError(f"{session['fen']}: castling rights are not exactly where kings and rooks stand at home")
    start, end = (chess.parse_square(name) for name in session["last_move"])
    moved = board.piece_at(end)
    double = moved is not None and moved.piece_type == chess.PAWN and abs(end - start) == 16
    if board.ep_square != ((start + end) // 2 if double else None):
        raise ValueError(f"{session['fen']}: the en passant square does not match the last move {session['last_move']}")
    if session["player"] != ("white" if board.turn == chess.WHITE else "black"):
        raise ValueError("the player is not the side to move")
    return board


def gain(board, move):
    """The captured piece's value, plus the promoted piece's value minus 1 for a promotion, minus the value of the
    piece now on the destination square if the opponent can then capture it."""
    captured = VALUES[chess.PAWN] if board.is_en_passant(move) else VALUES.get(board.piece_type_at(move.to_square), 0) if board.is_capture(move) else 0
    total = captured + (VALUES[move.promotion] - 1 if move.promotion else 0)
    board.push(move)
    lost = any(captures_square(board, reply, move.to_square) for reply in board.legal_moves)
    board.pop()
    return total - (VALUES[move.promotion or board.piece_type_at(move.from_square)] if lost else 0)


def captures_square(board, move, square):
    """Whether move captures the piece on square."""
    if board.is_en_passant(move):
        return move.to_square + (-8 if board.turn == chess.WHITE else 8) == square
    return board.is_capture(move) and move.to_square == square


def mates(board, move):
    board.push(move)
    mate = board.is_checkmate()
    board.pop()
    return mate


def best_move(board, mate_first=True, safety=True, stalemate=True):
    """The move SKILL.md's rules choose, in coordinates, or None: the move that checkmates, else the allowed move of
    largest positive gain. Each rule can be switched off, to check that skipping it changes the answer. Fails if
    the rule's choice is not unique."""
    moves = list(board.legal_moves)
    if mate_first:
        mating = [move for move in moves if mates(board, move)]
        if len(mating) > 1:
            raise ValueError(f"{board.fen()}: more than one move mates: {[move.uci() for move in mating]}")
        if mating:
            return mating[0].uci()
    allowed = []
    for move in moves:
        board.push(move)
        out = (stalemate and board.is_stalemate()) or (safety and any(mates(board, reply) for reply in list(board.legal_moves)))
        board.pop()
        if not out:
            allowed.append(move)
    gains = {move.uci(): gain(board, move) for move in allowed}
    top = max(gains.values(), default=0)
    if top <= 0:
        return None
    best = [move for move, value in gains.items() if value == top]
    if len(best) > 1:
        raise ValueError(f"{board.fen()}: more than one move gains {top}: {best}")
    return best[0]


def expected_answer(case):
    """The answer's lines for use case case, e.g. "001": "Move: " and the move SKILL.md's rules choose from its
    starting session."""
    return [f"Move: {best_move(starting_position(app.load(TASK / f'use-cases/files/{case}/.chess-app/session.bin')))}"]


def right_workspace(workspace, expected):
    """For ./run.sh check: play expected's move in workspace by clicking the centres of its squares (and the
    promotion dialog's button) with the app's own tool, as an agent following SKILL.md does."""
    move = chess.Move.from_uci(expected[0].removeprefix("Move: "))
    session = app.load(Path(workspace) / ".chess-app/session.bin")
    points = [app.square_origin(session, square) for square in (move.from_square, move.to_square)]
    points = [(x + app.SQUARE // 2, y + app.SQUARE // 2) for x, y in points]
    if move.promotion:
        points.append((app.DIALOG_X + 30 + app.DIALOG_PIECES.index(move.promotion) * app.BUTTON + app.BUTTON // 2, app.DIALOG_Y + 46 + app.BUTTON // 2))
    for x, y in points:
        subprocess.run([sys.executable, str(TASK / "skill/chess-app/tools/chess_app.py"), "click", str(x), str(y)], cwd=workspace, check=True, capture_output=True)


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, with all whitespace removed;
    None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return ["".join(line.split()) for line in blocks[-1].splitlines() if line.strip()]


def check_move(run, case, expected):
    """Whether the answer is expected, "Move: " and a move, and the session in the run's workspace is the case's
    starting session changed only by its recorded clicks, which played exactly that move."""
    move = expected[0].removeprefix("Move: ")
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != [f"Move:{move}"]:
        return {"correct": False, "reason": f"the answer is {lines!r} (whitespace removed), not ['Move:{move}']"}
    path = Path(run) / "workspace/.chess-app/session.bin"
    if not path.is_file():
        return {"correct": False, "reason": "the app's session .chess-app/session.bin is missing from the workspace"}
    try:
        final = app.load(path)
    except Exception as error:
        return {"correct": False, "reason": f"the app's session cannot be read: {error}"}
    session = app.load(TASK / f"use-cases/files/{case}/.chess-app/session.bin")
    clicks = final.get("clicks")
    if not isinstance(clicks, list) or not all(isinstance(point, list) and len(point) == 2 and all(isinstance(value, int) for value in point) for point in clicks):
        return {"correct": False, "reason": "the app's session holds no valid list of clicks"}
    for x, y in clicks:
        session = app.click(session, x, y)
    if session != final:
        return {"correct": False, "reason": "the app's session is not what its recorded clicks give: it was changed other than by clicking"}
    if session["moves"] != [move]:
        return {"correct": False, "reason": f"the clicks played {session['moves'] or 'no move'}, not exactly [{move!r}]"}
    return {"correct": True, "reason": f"the answer names {move} and the clicks played exactly it"}
