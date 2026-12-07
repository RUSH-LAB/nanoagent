"""Use case 004 of mate-in-n: two first moves both force mate."""

from mate import answer, check_answer

FEN = "1rrN2b1/4p3/3p3R/R1q1k3/6PN/4P1P1/3P2B1/b3Q1K1 w - - 0 1"  # the position the prompt gives
N = 2  # mate within this many of the side to move's moves
EXPECTED = answer(FEN, N)


def check(run):
    return check_answer(run, EXPECTED)
