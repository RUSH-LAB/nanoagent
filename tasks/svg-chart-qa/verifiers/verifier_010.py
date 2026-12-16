"""Use case 010 of svg-chart-qa: the largest value, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("010", "chart.svg", "largest_value")


def check(run):
    return check_answer(run, EXPECTED)
