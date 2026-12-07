"""Use case 002 of svg-chart-qa: the value of Papayas, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("002", "chart.svg", "value_of", ("Papayas",))


def check(run):
    return check_answer(run, EXPECTED)
