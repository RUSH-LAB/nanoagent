"""Use case 002 of tetris-verifier: a L with S, J, O to come."""

from drops import check_drop, expected

# The board in the screenshot (top row first), and what the message says: the piece in hand and the hidden ones.
BOARD = ['..........', '..........', '..........', '..........', '..........', '..........', '..########', '####.#.##.']
PIECE, HIDDEN = 'L', ['J', 'O', 'S']
EXPECTED = expected(BOARD, PIECE, HIDDEN)


def check(run):
    return check_drop(run, BOARD, PIECE, HIDDEN, EXPECTED)
