"""Use case 004 of pt-technical-signals: FAST.csv as of 2025-06-13."""

from signals import answer, bars, check_answer

# The date and windows the prompt asks for.
EXPECTED = answer(bars("004", "FAST.csv"), "2025-06-13", 5, 20, 14)


def check(run):
    return check_answer(run, EXPECTED)
