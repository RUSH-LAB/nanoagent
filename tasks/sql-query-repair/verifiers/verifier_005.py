"""Verifier for sql-query-repair case 005: the region-revenue report, checked on the student's three test databases and the boundary one for
seed 21 (repair.py)."""

from repair import check_answer, solution

REPORT = "region-revenue"
SEED = 21
EXPECTED = solution(REPORT)  # one right query, built from the report's terms


def check(run):
    return check_answer(run, REPORT, SEED)
