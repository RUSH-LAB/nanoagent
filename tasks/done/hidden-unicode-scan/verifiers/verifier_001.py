"""Use case 001 of hidden-unicode-scan: zero-width characters inside words, and a byte order mark at the start."""

from hidden import answer, check_answer

NAME = "reminder.txt"
EXPECTED = answer("001", NAME)


def check(run):
    return check_answer(run, "001", NAME)
