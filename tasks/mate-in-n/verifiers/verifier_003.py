"""Use case 003 of mate-in-n: one natural move only stalemates."""

from mate import answer, check_answer

FEN = "7B/8/8/1p1Q1P2/1R6/1K6/P3B3/2k5 w - - 0 1"  # the position the prompt gives
N = 1  # mate within this many of the side to move's moves
EXPECTED = answer(FEN, N)


def check(run):
    return check_answer(run, EXPECTED)
