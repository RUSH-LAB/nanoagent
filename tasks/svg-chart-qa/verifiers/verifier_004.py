"""Use case 004 of svg-chart-qa: which category is smallest, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("004", "chart.svg", "smallest")


def check(run):
    return check_answer(run, EXPECTED)
