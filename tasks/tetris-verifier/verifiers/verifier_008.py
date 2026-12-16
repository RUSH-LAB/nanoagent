"""Use case 008 of tetris-verifier: a L with I to come."""

from drops import check_drop, expected

# The board in the screenshot (top row first), and what the message says: the piece in hand and the hidden ones.
BOARD = ['..........', '..........', '..........', '###...###.', '#########.', '#########.', '#########.', '####.#####']
PIECE, HIDDEN = 'L', ['I']
EXPECTED = expected(BOARD, PIECE, HIDDEN)


def check(run):
    return check_drop(run, BOARD, PIECE, HIDDEN, EXPECTED)
