"""Use case 005 of triage-root-cause: the student's outage for seed 11, 20 services."""

from outage import check_root, root_lines

EXPECTED = root_lines("005")


def check(run):
    return check_root(run, EXPECTED)
