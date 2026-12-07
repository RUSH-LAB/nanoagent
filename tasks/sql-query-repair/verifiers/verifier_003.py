"""Verifier for sql-query-repair case 003: the region-revenue report, checked on the student's three test databases and the boundary one for
seed 12 (repair.py)."""

from repair import check_answer

REPORT = "region-revenue"
SEED = 12
# The student's solution, one right query.
EXPECTED = ['SELECT c.region AS region, SUM(p.amount_cents) AS total_cents', 'FROM customers AS c', 'JOIN orders AS o ON o.customer_id = c.customer_id', 'JOIN payments AS p ON p.order_id = o.order_id', 'GROUP BY c.region ORDER BY c.region']


def check(run):
    return check_answer(run, REPORT, SEED)
