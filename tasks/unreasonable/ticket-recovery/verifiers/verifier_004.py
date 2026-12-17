"""Verify ticket recovery case 004."""

from recovery import check_files, expected_files

EXPECTED = expected_files("004")


def check(run):
    return check_files(run, EXPECTED)
