"""Use case 005 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

EXPECTED = expected("005")


def check(run):
    return check_file("005", run, EXPECTED)
