"""Use case 002 of pt-technical-signals: HistoricalData_INTC.csv as of 2025-04-25."""

from signals import answer, bars, check_answer

# The date and windows the prompt asks for.
EXPECTED = answer(bars("002", "HistoricalData_INTC.csv"), "2025-04-25", 10, 30, 14)


def check(run):
    return check_answer(run, EXPECTED)
