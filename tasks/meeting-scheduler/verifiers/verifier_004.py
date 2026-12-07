"""Use case 004 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

EXPECTED = expected("004")


def check(run):
    return check_file("004", run, EXPECTED)
