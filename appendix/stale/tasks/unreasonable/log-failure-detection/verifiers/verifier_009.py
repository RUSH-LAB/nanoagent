"""Use case 009 of log-failure-detection: the final status of the jobs its crontab.txt starts on one date, from its scheduler.log."""

from datetime import date

from jobs import answer, check_answer, due

JOBS = due("009", date(2026, 3, 1))  # the date the prompt gives
EXPECTED = answer("009", JOBS)


def check(run):
    return check_answer(run, EXPECTED)
