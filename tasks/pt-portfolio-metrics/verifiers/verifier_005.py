"""Use case 005 of pt-portfolio-metrics."""

from metrics import check as check_answer
from metrics import read_csv, solve  # noqa: F401

# The risk-free rate the message gives, and the series' periods in a year (monthly).
EXPECTED, VALUES = solve(read_csv("005", "fund_statement_values.csv", "Value"), 0.04, 12)


def check(run):
    return check_answer(run, EXPECTED, VALUES)
