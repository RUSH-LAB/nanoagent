"""Verify ticket recovery case 007."""

from recovery import check_files, expected_files

EXPECTED = expected_files("007")


def check(run):
    return check_files(run, EXPECTED)
