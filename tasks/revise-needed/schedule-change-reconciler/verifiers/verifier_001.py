"""Use case 001 of schedule-change-reconciler: the export and change log in use-cases/files/001."""

from schedule import check_schedule, expected_lines

EXPECTED = expected_lines("001")


def check(run):
    return check_schedule(run, "001")
