"""Use case 007 of svg-chart-qa: how many more titles the Celtics have than the Lakers, read off the bar chart."""

from chart import check_answer, expected

# The question, as the message asks it.
EXPECTED = expected("007", "chart.svg", "difference", ("Celtics", "Lakers"))


def check(run):
    return check_answer(run, EXPECTED)
