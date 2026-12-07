"""Use case 001 of svg-chart-qa: how many more gold medals JPN won than GBR, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("001", "chart.svg", "difference", ("JPN", "GBR"))


def check(run):
    return check_answer(run, EXPECTED)
