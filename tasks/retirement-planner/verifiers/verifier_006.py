"""Use case 006 of retirement-planner: a young saver with no rates given, so all three defaults apply."""

from retire import check_answer, answer

EXPECTED = answer(age=28, investments_cents=6000000, income_cents=9500000, expenses_cents=4800000)


def check(run):
    return check_answer(run, EXPECTED)
