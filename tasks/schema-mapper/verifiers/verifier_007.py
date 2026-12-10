"""Use case 007 of schema-mapper: report1765.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("007/report1765.csv")


def check(run):
    return check_mapping(run, EXPECTED)
