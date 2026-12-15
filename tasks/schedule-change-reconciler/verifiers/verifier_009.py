"""Use case 009 of schedule-change-reconciler: the export and change log in use-cases/files/009."""

from schedule import check_schedule, expected_lines

EXPECTED = expected_lines("009")


def check(run):
    return check_schedule(run, "009")
