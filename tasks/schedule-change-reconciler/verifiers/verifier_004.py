"""Use case 004 of schedule-change-reconciler: the export and change log in use-cases/files/004."""

from schedule import check_schedule, expected_lines

EXPECTED = expected_lines("004")


def check(run):
    return check_schedule(run, "004")
