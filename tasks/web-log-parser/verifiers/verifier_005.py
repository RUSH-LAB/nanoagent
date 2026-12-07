"""Use case 005 of web-log-parser: no refused connections at all: resets and buffering notes mention upstream, client timeouts are timeouts."""

from weblog import answer, check_answer

EXPECTED = answer("005", "error.log")


def check(run):
    return check_answer(run, EXPECTED)
