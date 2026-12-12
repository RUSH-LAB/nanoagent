"""Use case 005 of chess-app-move: Sofia Iturra's 62nd move, as Black, after White's 62nd, in the club match game, where she played f5."""

import chess
from move import best_move, check_move

EXPECTED = best_move("005/match-round-2.pgn", game=0, move=62, side=chess.BLACK, played="f5")


def check(run):
    return check_move(run, EXPECTED)
