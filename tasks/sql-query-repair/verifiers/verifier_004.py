"""Verifier for sql-query-repair case 004: the overdue-count report, checked on the student's three test databases and the boundary one for
seed 3 (repair.py)."""

from repair import check_answer, solution

REPORT = "overdue-count"
SEED = 3
EXPECTED = solution(REPORT)  # one right query, built from the report's terms


def check(run):
    return check_answer(run, REPORT, SEED)
