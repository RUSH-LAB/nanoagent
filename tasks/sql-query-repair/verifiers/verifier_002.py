"""Verifier for sql-query-repair case 002: the overdue-count report, checked on the student's three test databases and the boundary one for
seed 7 (repair.py)."""

from repair import check_answer

REPORT = "overdue-count"
SEED = 7
# The student's solution, one right query.
EXPECTED = ['SELECT c.region AS region, COUNT(*) AS overdue_orders', 'FROM customers AS c', 'JOIN orders AS o ON o.customer_id = c.customer_id', "WHERE o.status = 'OPEN' AND o.due_date < '2026-10-01'", 'GROUP BY c.region ORDER BY c.region']


def check(run):
    return check_answer(run, REPORT, SEED)
