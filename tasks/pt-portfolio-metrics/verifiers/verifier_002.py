"""Use case 002 of pt-portfolio-metrics."""

from metrics import check as check_answer
from metrics import read_csv, solve  # noqa: F401

# The risk-free rate the message gives, and the series' periods in a year (trading days).
EXPECTED, VALUES = solve(read_csv("002", "VMFXX_prices.csv", "NAV"), 0.0, 252)


def check(run):
    return check_answer(run, EXPECTED, VALUES)
