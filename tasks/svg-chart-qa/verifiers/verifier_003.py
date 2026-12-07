"""Use case 003 of svg-chart-qa: how many bars are above 166, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("003", "chart.svg", "count_above", (), 166)


def check(run):
    return check_answer(run, EXPECTED)
