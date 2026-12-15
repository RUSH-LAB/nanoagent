"""Verifier for sql-query-repair case 010: the pairs of bookings that conflict (reports.py)."""

from repair import check_answer
from reports import QUERIES, databases

REPORT = "booking-conflicts"
DATABASES = databases(REPORT, "010")
EXPECTED = QUERIES[REPORT]  # one right query


def check(run):
    return check_answer(run, REPORT, DATABASES)
