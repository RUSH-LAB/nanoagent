"""Use case 001 of college-savings: ten years away, no rates or budget given, so the default return and inflation."""

from plan import check_answer, expected

EXPECTED = expected(months=120, savings_cents=800000, cost_cents=2500000, years=4)


def check(run):
    return check_answer(run, EXPECTED)
