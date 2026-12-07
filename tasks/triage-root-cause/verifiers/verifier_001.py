"""Use case 001 of triage-root-cause: the student's outage for seed 4, 14 services."""

from outage import check_root, root_lines

EXPECTED = root_lines("001")


def check(run):
    return check_root(run, EXPECTED)
