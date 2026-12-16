"""Use case 009 of retirement-planner: two accounts to add together, the return given and the growth rates left to their defaults."""

from retire import check_answer, answer

EXPECTED = answer(age=42, investments_cents=47000000, income_cents=15000000, expenses_cents=9000000, return_bps=800)


def check(run):
    return check_answer(run, EXPECTED)
