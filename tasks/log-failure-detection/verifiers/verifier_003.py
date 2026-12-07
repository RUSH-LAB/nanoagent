"""Use case 003 of log-failure-detection: each job's final status from the jobs the prompt names and its scheduler.log."""

from jobs import answer, check_answer

JOBS = ["db-vacuum", "cert-renewal-check"]  # as the prompt names them
EXPECTED = answer("003", JOBS)


def check(run):
    return check_answer(run, EXPECTED)
