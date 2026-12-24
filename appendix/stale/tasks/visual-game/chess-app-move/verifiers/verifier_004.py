"""Use case 004 of chess-app-move: the person's 67th move as Black in the coach's annotated game, where they promoted with g1=Q; the side lines are not the game."""

import chess
from move import best_move, check_move

EXPECTED = best_move("004/andrei-vs-scamp-annotated.pgn", game=0, move=67, side=chess.BLACK, played="g1=Q")


def check(run):
    return check_move(run, EXPECTED)
