"""Use case 004 of tetris-verifier: a Z with L, T to come."""

from drops import check_drop, expected

# The board in the screenshot (top row first), and what the message says: the piece in hand and the hidden ones.
BOARD = ['..........', '..........', '..........', '..........', '.#...##.##', '###.######', '##.###..#.', '##.#.####.']
PIECE, HIDDEN = 'Z', ['L', 'T']
EXPECTED = expected(BOARD, PIECE, HIDDEN)


def check(run):
    return check_drop(run, BOARD, PIECE, HIDDEN, EXPECTED)
