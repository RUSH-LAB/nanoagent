"""Use case 008 of schedule-change-reconciler: the export and change log in use-cases/files/008."""

from schedule import check_schedule, expected_lines

EXPECTED = expected_lines("008")


def check(run):
    return check_schedule(run, "008")
