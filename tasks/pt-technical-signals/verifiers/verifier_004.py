"""Use case 004 of pt-technical-signals: VRTA.csv as of 2025-07-03."""

from signals import answer, bars, check_answer

# The date and windows the prompt asks for.
EXPECTED = answer(bars("004", "VRTA.csv"), "2025-07-03", 5, 20, 14)


def check(run):
    return check_answer(run, EXPECTED)
