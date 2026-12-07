"""Use case 005 of chess-best-move: Lichess puzzle 19qgq, the position the person has."""

from moves import check_move, expected

# The puzzle's FEN before the opponent's first move, and that move: what the person's position is.
EXPECTED = expected("5R1K/5P2/5kr1/8/8/8/8/8 w - - 5 77", "f8g8")


def check(run):
    return check_move(run, EXPECTED)
