"""Use case 005 of mate-in-n: Black to move."""

from mate import answer, check_answer

FEN = "2b5/8/8/6p1/5k2/6n1/5pPK/8 b - - 0 1"  # the position the prompt gives
N = 2  # mate within this many of the side to move's moves
EXPECTED = answer(FEN, N)


def check(run):
    return check_answer(run, EXPECTED)
