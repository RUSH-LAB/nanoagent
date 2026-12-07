"""Use case 002 of mate-in-n: the key is a promotion to a knight."""

from mate import answer, check_answer

FEN = "8/2K1p1P1/4N1P1/3k4/5Q2/8/8/8 w - - 0 1"  # the position the prompt gives
N = 2  # mate within this many of the side to move's moves
EXPECTED = answer(FEN, N)


def check(run):
    return check_answer(run, EXPECTED)
