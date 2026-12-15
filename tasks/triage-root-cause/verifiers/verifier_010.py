"""Use case 010 of triage-root-cause: two candidates tie on the count and on the second they first alerted, decided by the name."""

from outage import check_root, root_lines

EXPECTED = root_lines("010")


def check(run):
    return check_root(run, EXPECTED)
