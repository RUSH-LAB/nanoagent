"""Use case 002 of triage-root-cause: the student's outage for seed 2, 20 services."""

from outage import check_root, root_lines

EXPECTED = root_lines("002")


def check(run):
    return check_root(run, EXPECTED)
