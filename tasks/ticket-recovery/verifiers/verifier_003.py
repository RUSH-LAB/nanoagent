"""Verify ticket recovery case 003."""

from recovery import check_files, expected_files

EXPECTED = expected_files("003")


def check(run):
    return check_files(run, EXPECTED)
