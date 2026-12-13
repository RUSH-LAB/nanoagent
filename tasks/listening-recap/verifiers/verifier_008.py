"""Use case 008 of listening-recap: the recap from 2025-04-01 to 2025-06-30, the period the message names."""

from recap import check_recap, recap

EXPECTED = recap("008", "2025-04-01", "2025-06-30")


def check(run):
    return check_recap(run, EXPECTED)
