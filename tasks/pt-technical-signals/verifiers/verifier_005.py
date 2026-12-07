"""Use case 005 of pt-technical-signals: CZBC.csv as of 2025-06-06."""

from signals import answer, bars, check_answer

# The date and windows the prompt asks for.
EXPECTED = answer(bars("005", "CZBC.csv"), "2025-06-06", 10, 30, 14)


def check(run):
    return check_answer(run, EXPECTED)
