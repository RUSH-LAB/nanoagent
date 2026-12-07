"""Use case 003 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

EXPECTED = expected("003")


def check(run):
    return check_file("003", run, EXPECTED)
