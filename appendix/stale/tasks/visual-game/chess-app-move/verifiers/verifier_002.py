"""Use case 002 of chess-app-move: the person's 20th move as White in round 3 of the arena file, the game they lost to the FM, where they played h4."""

import chess
from move import best_move, check_move

EXPECTED = best_move("002/wednesday-arena.pgn", game=2, move=20, side=chess.WHITE, played="h4")


def check(run):
    return check_move(run, EXPECTED)
