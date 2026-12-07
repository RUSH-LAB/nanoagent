"""The submission's exact search (src/plugin/tools_dev/make_boards.py), unchanged: a puzzle's position and every
move that forces mate in the fewest moves, by python-chess."""

import chess


def position(fen: str, first: str) -> chess.Board:
    """The puzzle's position: its FEN after the opponent's first move."""
    board = chess.Board(fen)
    board.push_uci(first)
    return chess.Board(board.fen())


def mates_within(board: chess.Board, depth: int) -> bool:
    """Whether the side to move can force checkmate within ``depth`` of its own moves."""
    for move in list(board.legal_moves):
        board.push(move)
        won = wins_after(board, depth)
        board.pop()
        if won:
            return True
    return False


def wins_after(board: chess.Board, depth: int) -> bool:
    """After the attacker's move: whether every defense still loses to mate within ``depth`` moves in all."""
    if board.is_checkmate():
        return True
    if depth == 1 or board.is_game_over():
        return False
    for reply in list(board.legal_moves):
        board.push(reply)
        won = mates_within(board, depth - 1)
        board.pop()
        if not won:
            return False
    return True


def best_moves(board: chess.Board) -> tuple[int, list[str]] | None:
    """(the fewest moves to a forced mate, 1 or 2, and every move that forces it), or None."""
    for depth in (1, 2):
        best = []
        for move in list(board.legal_moves):
            board.push(move)
            if wins_after(board, depth):
                best.append(move.uci())
            board.pop()
        if best:
            return depth, sorted(best)
    return None


def without_rights(board: chess.Board) -> chess.Board:
    parts = board.fen().split()
    parts[2], parts[3] = "-", "-"
    return chess.Board(" ".join(parts))
