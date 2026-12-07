"""Use case 008 of web-log-parser: a window across midnight, from 11 p.m. on March 14 up to 1 a.m. on March 15."""

from weblog import answer, check_answer

EXPECTED = answer("008", "error.log", since="2026/03/14 23:00:00", until="2026/03/15 01:00:00")


def check(run):
    return check_answer(run, EXPECTED)
