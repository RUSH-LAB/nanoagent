"""Use case 009 of web-log-parser: a clinic portal's log of mostly warn, notice and info entries, all of which count."""

from weblog import answer, check_answer

EXPECTED = answer("009", "error.log")


def check(run):
    return check_answer(run, EXPECTED)
