"""Use case 004 of svg-chart-qa: the smallest value, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("004", "chart.svg", "smallest_value")


def check(run):
    return check_answer(run, EXPECTED)
