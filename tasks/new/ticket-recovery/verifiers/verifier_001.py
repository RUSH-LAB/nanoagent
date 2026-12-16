"""Verify ticket recovery case 001."""

from recovery import check_files, expected_files

EXPECTED = expected_files("001")


def check(run):
    return check_files(run, EXPECTED)
