"""Use case 010 of web-log-parser: the 2 to 4 a.m. maintenance window, in which the log has no entry."""

from weblog import answer, check_answer

EXPECTED = answer("010", "error.log", since="2026/11/02 02:00:00", until="2026/11/02 04:00:00")


def check(run):
    return check_answer(run, EXPECTED)
