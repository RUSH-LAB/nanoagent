"""Use case 004 of chess-best-move: Lichess puzzle 2Qu17, the position the person has."""

from moves import check_move, expected

# The puzzle's FEN before the opponent's first move, and that move: what the person's position is.
EXPECTED = expected("8/6P1/3n1KBk/8/8/8/1p6/8 b - - 2 52", "b2b1q")


def check(run):
    return check_move(run, EXPECTED)
