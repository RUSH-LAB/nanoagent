"""Use case 003 of chess-best-move: Lichess puzzle 0xS2c, the position the person has."""

from moves import check_move, expected

# The puzzle's FEN before the opponent's first move, and that move: what the person's position is.
EXPECTED = expected("8/7p/6p1/5nB1/4kPK1/8/7P/8 w - - 5 48", "h2h3")


def check(run):
    return check_move(run, EXPECTED)
