"""Use case 010 of listening-recap: the recap from 2025-10-01 to 2025-11-30, the period the message names."""

from recap import check_recap, recap

EXPECTED = recap("010", "2025-10-01", "2025-11-30")


def check(run):
    return check_recap(run, EXPECTED)
