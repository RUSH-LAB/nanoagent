"""Use case 005 of pt-technical-signals: PNWD.csv as of 2025-10-23."""

from signals import answer, bars, check_answer

# The date and windows the prompt asks for.
EXPECTED = answer(bars("005", "PNWD.csv"), "2025-10-23", 10, 20, 14)


def check(run):
    return check_answer(run, EXPECTED)
