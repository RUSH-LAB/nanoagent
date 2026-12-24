"""Use case 006 of tetris-verifier: a J with I, O, S to come."""

from drops import check_drop, expected

# The board in the screenshot (top row first), and what the message says: the piece in hand and the hidden ones.
BOARD = ['..........', '..........', '..........', '..........', '#####..###', '########..', '#####..###', '.###.##...']
PIECE, HIDDEN = 'J', ['I', 'O', 'S']
EXPECTED = expected(BOARD, PIECE, HIDDEN)


def check(run):
    return check_drop(run, BOARD, PIECE, HIDDEN, EXPECTED)
