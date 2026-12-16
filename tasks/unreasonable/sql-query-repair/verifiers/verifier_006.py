"""Verifier for sql-query-repair case 006: the completed ballot of voter 1042 (reports.py)."""

from repair import check_answer
from reports import QUERIES, databases

REPORT = "ballot"
DATABASES = databases(REPORT, "006")
EXPECTED = QUERIES[REPORT]  # one right query


def check(run):
    return check_answer(run, REPORT, DATABASES)
