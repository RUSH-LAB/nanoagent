"""Use case 003 of pt-portfolio-metrics."""

from metrics import check as check_answer
from metrics import read_csv, solve  # noqa: F401

# The risk-free rate the message gives, and the series' periods in a year (trading days).
EXPECTED, VALUES = solve([{"date": "2025-01-02", "nav": 10000.0}, {"date": "2025-01-03", "nav": 10500.0}], 0.02, 252)


def check(run):
    return check_answer(run, EXPECTED, VALUES)
