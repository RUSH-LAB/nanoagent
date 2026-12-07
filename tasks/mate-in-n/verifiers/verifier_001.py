"""Use case 001 of mate-in-n: the pawn on the seventh promotes, but promoting is not the key."""

from mate import answer, check_answer

FEN = "8/k1P5/1R6/1K6/8/8/8/8 w - - 0 1"  # the position the prompt gives
N = 2  # mate within this many of the side to move's moves
EXPECTED = answer(FEN, N)


def check(run):
    return check_answer(run, EXPECTED)
