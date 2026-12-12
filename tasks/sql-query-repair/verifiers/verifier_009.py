"""Verifier for sql-query-repair case 009: September's visits by location, in either version of the database (reports.py)."""

from repair import check_answer
from reports import QUERIES, databases

REPORT = "visit-counts"
DATABASES = databases(REPORT, "009")
EXPECTED = QUERIES[REPORT]  # one right query


def check(run):
    return check_answer(run, REPORT, DATABASES)
