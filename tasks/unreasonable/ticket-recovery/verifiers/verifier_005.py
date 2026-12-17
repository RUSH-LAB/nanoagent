"""Verify ticket recovery case 005."""

from recovery import check_files, expected_files

EXPECTED = expected_files("005")


def check(run):
    return check_files(run, EXPECTED)
