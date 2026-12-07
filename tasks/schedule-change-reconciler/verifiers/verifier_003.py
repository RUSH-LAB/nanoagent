"""Use case 003 of schedule-change-reconciler: the export and change log in use-cases/files/003."""

from schedule import check_schedule, expected_lines

EXPECTED = expected_lines("003")


def check(run):
    return check_schedule(run, "003")
