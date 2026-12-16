"""Use case 010 of tetris-verifier: a O with I, T to come."""

from drops import check_drop, expected

# The board in the screenshot (top row first), and what the message says: the piece in hand and the hidden ones.
BOARD = ['..........', '..........', '..........', '..........', '..........', '..........', '.....#....', '..#.######']
PIECE, HIDDEN = 'O', ['I', 'T']
EXPECTED = expected(BOARD, PIECE, HIDDEN)


def check(run):
    return check_drop(run, BOARD, PIECE, HIDDEN, EXPECTED)
