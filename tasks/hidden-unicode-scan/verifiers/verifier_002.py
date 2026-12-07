"""Use case 002 of hidden-unicode-scan: Trojan Source: bidi controls that make code read differently from how it runs."""

from hidden import answer, check_answer

NAME = "access.py"
EXPECTED = answer("002", NAME)


def check(run):
    return check_answer(run, "002", NAME)
