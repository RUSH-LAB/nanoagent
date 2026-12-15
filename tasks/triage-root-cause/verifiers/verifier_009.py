"""Use case 009 of triage-root-cause: the earliest alert is a front end explained by the root."""

from outage import check_root, root_lines

EXPECTED = root_lines("009")


def check(run):
    return check_root(run, EXPECTED)
