"""Use case 008 of svg-chart-qa: how many bars are above 5, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("008", "chart.svg", "count_above", (), 5)


def check(run):
    return check_answer(run, EXPECTED)
