"""Use case 005 of svg-chart-qa: the value of Federer, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("005", "chart.svg", "value_of", ("Federer",))


def check(run):
    return check_answer(run, EXPECTED)
