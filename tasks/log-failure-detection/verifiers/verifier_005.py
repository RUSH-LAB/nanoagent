"""Use case 005 of log-failure-detection: each job's final status from its jobs.txt and scheduler.log."""

from jobs import answer, check_answer

EXPECTED = answer("005")


def check(run):
    return check_answer(run, EXPECTED)
