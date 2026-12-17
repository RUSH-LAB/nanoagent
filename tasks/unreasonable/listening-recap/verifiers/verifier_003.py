"""Use case 003 of listening-recap: the recap from 2024-01-01 to 2024-12-31, the period the message names."""

from recap import check_recap, recap

EXPECTED = recap("003", "2024-01-01", "2024-12-31")


def check(run):
    return check_recap(run, EXPECTED)
