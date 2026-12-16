"""Use case 001 of pt-technical-signals: KO.csv as of 2025-03-31."""

from signals import answer, bars, check_answer

# The date and windows the prompt asks for.
EXPECTED = answer(bars("001", "KO.csv"), "2025-03-31", 20, 50, 14)


def check(run):
    return check_answer(run, EXPECTED)
