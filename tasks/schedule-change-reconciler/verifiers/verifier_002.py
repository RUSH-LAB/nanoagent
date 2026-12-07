"""Use case 002 of schedule-change-reconciler: the export and change log in use-cases/files/002."""

from schedule import check_schedule, expected_lines

EXPECTED = expected_lines("002")


def check(run):
    return check_schedule(run, "002")
