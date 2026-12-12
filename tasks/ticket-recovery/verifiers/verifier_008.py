"""Verify ticket recovery case 008."""

from recovery import check_files, expected_files

EXPECTED = expected_files("008")


def check(run):
    return check_files(run, EXPECTED)
