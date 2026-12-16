"""Verifier for sql-query-repair case 008: the fee of each completed delivery (reports.py)."""

from repair import check_answer
from reports import QUERIES, databases

REPORT = "delivery-fees"
DATABASES = databases(REPORT, "008")
EXPECTED = QUERIES[REPORT]  # one right query


def check(run):
    return check_answer(run, REPORT, DATABASES)
