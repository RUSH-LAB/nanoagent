"""Use case 004 of log-failure-detection: each job's final status from the jobs the prompt names and its scheduler.log."""

from jobs import answer, check_answer

JOBS = ["import-bank-feeds", "reconcile-payments", "generate-invoices", "archive-reports", "notify-overdue"]  # as the prompt names them
EXPECTED = answer("004", JOBS)


def check(run):
    return check_answer(run, EXPECTED)
