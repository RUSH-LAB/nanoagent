"""Use case 002 of chess-best-move: Lichess puzzle 1hdF1, the position the person has."""

from moves import check_move, expected

# The puzzle's FEN before the opponent's first move, and that move: what the person's position is.
EXPECTED = expected("8/8/3R4/4N3/4ppb1/4k3/4r3/6K1 b - - 1 57", "g4f3")


def check(run):
    return check_move(run, EXPECTED)
