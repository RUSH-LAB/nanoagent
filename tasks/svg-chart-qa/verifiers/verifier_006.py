"""Use case 006 of svg-chart-qa: the value of Toronto, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("006", "chart.svg", "value_of", ("Toronto",))


def check(run):
    return check_answer(run, EXPECTED)
