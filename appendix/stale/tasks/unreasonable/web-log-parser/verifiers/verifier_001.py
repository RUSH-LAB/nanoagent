"""Use case 001 of web-log-parser: a night's log: refused connections to the upstream count as connection refused, timeouts as timeout."""

from weblog import answer, check_answer

EXPECTED = answer("001", "error.log")


def check(run):
    return check_answer(run, EXPECTED)
