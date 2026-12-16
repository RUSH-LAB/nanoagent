"""Use case 009 of svg-chart-qa: the smallest category, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("009", "chart.svg", "smallest_label")


def check(run):
    return check_answer(run, EXPECTED)
