"""Use case 008 of triage-root-cause: an alerting service reaches the root only through a service that never alerted."""

from outage import check_root, root_lines

EXPECTED = root_lines("008")


def check(run):
    return check_root(run, EXPECTED)
