"""Verify ticket recovery case 006."""

from recovery import check_files, expected_files

EXPECTED = expected_files("006")


def check(run):
    return check_files(run, EXPECTED)
