"""Verifier for sql-query-repair case 003: the region-revenue report, checked on the case's own database, the
student's three test databases and the boundary one for seed 12 (repair.py)."""

from repair import check_answer, databases, solution

REPORT = "region-revenue"
SEED = 12
DATABASES = databases(REPORT, "003", SEED)
EXPECTED = solution(REPORT)  # one right query, built from the report's terms


def check(run):
    return check_answer(run, REPORT, DATABASES)
