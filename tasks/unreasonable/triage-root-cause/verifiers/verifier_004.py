"""Use case 004 of triage-root-cause: the student's outage for seed 5, 20 services."""

from outage import check_root, root_lines

EXPECTED = root_lines("004")


def check(run):
    return check_root(run, EXPECTED)
