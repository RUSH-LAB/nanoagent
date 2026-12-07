"""Use case 003 of triage-root-cause: the student's outage for seed 9, 20 services."""

from outage import check_root, root_lines

EXPECTED = root_lines("003")


def check(run):
    return check_root(run, EXPECTED)
