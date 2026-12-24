"""Use case 001 of log-failure-detection: each job's final status from the jobs the prompt names and its scheduler.log."""

from jobs import answer, check_answer

JOBS = ['etl-orders', 'etl-customers', 'rebuild-search-index', 'export-finance', 'nightly-backup', 'purge-temp-files']  # as the prompt names them
EXPECTED = answer("001", JOBS)


def check(run):
    return check_answer(run, EXPECTED)
