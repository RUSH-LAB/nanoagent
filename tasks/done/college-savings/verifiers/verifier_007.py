"""Use case 007 of college-savings: enrollment exactly a year away, so the cost rises once at month 12 before the first bill is paid."""

from plan import check_answer, expected

EXPECTED = expected(months=12, savings_cents=1200000, cost_cents=1500000, years=4, budget_cents=150000)


def check(run):
    return check_answer(run, EXPECTED)
