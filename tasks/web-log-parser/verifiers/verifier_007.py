"""Use case 007 of web-log-parser: the half hour before a 3:30 restart: the window stops before 03:30:00."""

from weblog import answer, check_answer

EXPECTED = answer("007", "error.log", since="2026/08/19 03:00:00", until="2026/08/19 03:30:00")


def check(run):
    return check_answer(run, EXPECTED)
