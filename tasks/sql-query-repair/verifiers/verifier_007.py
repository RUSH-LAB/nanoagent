"""Verifier for sql-query-repair case 007: each job's tool and paid labor costs (reports.py)."""

from repair import check_answer
from reports import QUERIES, databases

REPORT = "job-costs"
DATABASES = databases(REPORT, "007")
EXPECTED = QUERIES[REPORT]  # one right query


def check(run):
    return check_answer(run, REPORT, DATABASES)
