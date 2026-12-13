"""Use case 005 of listening-recap: the recap from 2025-07-03 to 2025-07-09, the period the message names."""

from recap import check_recap, recap

EXPECTED = recap("005", "2025-07-03", "2025-07-09")


def check(run):
    return check_recap(run, EXPECTED)
