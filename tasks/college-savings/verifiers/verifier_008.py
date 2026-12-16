"""Use case 008 of college-savings: nothing saved, a one-year program eight years out, cash earning no interest."""

from plan import check_answer, expected

EXPECTED = expected(months=96, savings_cents=0, cost_cents=1400000, years=1, return_bps=0)


def check(run):
    return check_answer(run, EXPECTED)
