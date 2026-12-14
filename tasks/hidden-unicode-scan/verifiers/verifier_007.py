"""Use case 007 of hidden-unicode-scan: non-BMP column count, non-printing tag run, and framed tag message."""

from hidden import answer, check_answer

NAME = "release_checklist.txt"
EXPECTED = answer("007", NAME)


def check(run):
    return check_answer(run, "007", NAME)
