"""Use case 006 of schedule-change-reconciler: the export and change log in use-cases/files/006."""

from schedule import check_schedule, expected_lines

EXPECTED = expected_lines("006")


def check(run):
    return check_schedule(run, "006")
