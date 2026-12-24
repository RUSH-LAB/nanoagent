"""Use case 001 of chess-app-move: the person's 20th move as White in their one game, where they played Rg1."""

import chess
from move import best_move, check_move

EXPECTED = best_move("001/game.pgn", game=0, move=20, side=chess.WHITE, played="Rg1")


def check(run):
    return check_move(run, EXPECTED)
