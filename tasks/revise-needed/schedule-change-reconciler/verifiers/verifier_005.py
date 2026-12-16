"""Use case 005 of schedule-change-reconciler: the export and change log in use-cases/files/005."""

from schedule import check_schedule, expected_lines

EXPECTED = expected_lines("005")


def check(run):
    return check_schedule(run, "005")
