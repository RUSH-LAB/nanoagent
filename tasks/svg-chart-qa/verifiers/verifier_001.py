"""Use case 001 of svg-chart-qa: how much larger Limes is than Papayas, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("001", "chart.svg", "difference", ("Limes", "Papayas"))


def check(run):
    return check_answer(run, EXPECTED)
