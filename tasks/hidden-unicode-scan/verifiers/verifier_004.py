"""Use case 004 of hidden-unicode-scan: Cyrillic and Greek look-alikes in Latin words, next to real Russian and Greek words."""

from hidden import answer, check_answer

NAME = "notice.txt"
EXPECTED = answer("004", NAME)


def check(run):
    return check_answer(run, "004", NAME)
