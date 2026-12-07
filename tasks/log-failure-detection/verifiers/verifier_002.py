"""Use case 002 of log-failure-detection: each job's final status from the jobs the prompt names and its scheduler.log."""

from jobs import answer, check_answer

JOBS = ["send-digest-emails", "sync-inventory", "refresh-dashboards", "rotate-logs"]  # as the prompt names them
EXPECTED = answer("002", JOBS)


def check(run):
    return check_answer(run, EXPECTED)
