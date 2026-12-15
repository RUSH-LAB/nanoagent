"""Use case 007 of triage-root-cause: two candidates tie; the winner's first alert is a warning."""

from outage import check_root, root_lines

EXPECTED = root_lines("007")


def check(run):
    return check_root(run, EXPECTED)
