"""Use case 006 of triage-root-cause: two candidates tie, decided by the first alert; the export is grouped by service."""

from outage import check_root, root_lines

EXPECTED = root_lines("006")


def check(run):
    return check_root(run, EXPECTED)
