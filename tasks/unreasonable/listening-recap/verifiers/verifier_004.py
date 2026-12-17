"""Use case 004 of listening-recap: the recap from 2025-06-01 to 2025-08-31, the period the message names."""

from recap import check_recap, recap

EXPECTED = recap("004", "2025-06-01", "2025-08-31")


def check(run):
    return check_recap(run, EXPECTED)
