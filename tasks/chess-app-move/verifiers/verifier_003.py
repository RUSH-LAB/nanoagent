"""Use case 003 of chess-app-move: the person's 26th move as Black, after White's 26th, where they played hxg2+."""

import chess
from move import best_move, check_move

EXPECTED = best_move("003/game.pgn", game=0, move=26, side=chess.BLACK, played="hxg2+")


def check(run):
    return check_move(run, EXPECTED)
