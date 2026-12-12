"""Verifier for sql-query-repair case 005: the region-revenue report, checked on the case's own database, the
student's three test databases and the boundary one for seed 21 (repair.py)."""

from repair import check_answer, databases, solution

REPORT = "region-revenue"
SEED = 21
DATABASES = databases(REPORT, "005", SEED)
EXPECTED = solution(REPORT)  # one right query, built from the report's terms


def check(run):
    return check_answer(run, REPORT, DATABASES)
