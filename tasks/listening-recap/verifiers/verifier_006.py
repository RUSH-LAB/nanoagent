"""Use case 006 of listening-recap: the recap from 2025-01-01 to 2025-12-31, the period the message names."""

from recap import check_recap, recap

EXPECTED = recap("006", "2025-01-01", "2025-12-31")


def check(run):
    return check_recap(run, EXPECTED)
