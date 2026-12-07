"""Use case 001 of chess-best-move: Lichess puzzle 18gFE, the position the person has."""

from moves import check_move, expected

# The puzzle's FEN before the opponent's first move, and that move: what the person's position is.
EXPECTED = expected("4q3/8/6b1/k1QK4/3B4/8/8/8 b - - 5 97", "a5a6")


def check(run):
    return check_move(run, EXPECTED)
