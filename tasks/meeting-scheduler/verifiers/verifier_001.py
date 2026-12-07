"""Use case 001 of meeting-scheduler: a week whose meetings cannot all be held; any schedule holding the most is right."""

from schedule import check_file, expected

EXPECTED = expected("001")


def check(run):
    return check_file("001", run, EXPECTED)
