"""Verify ticket recovery case 002."""

from recovery import check_files, expected_files

EXPECTED = expected_files("002")


def check(run):
    return check_files(run, EXPECTED)
