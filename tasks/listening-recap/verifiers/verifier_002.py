"""Use case 002 of listening-recap: the recap from 2025-03-01 to 2025-03-31, the period the message names."""

from recap import check_recap, recap

EXPECTED = recap("002", "2025-03-01", "2025-03-31")


def check(run):
    return check_recap(run, EXPECTED)
