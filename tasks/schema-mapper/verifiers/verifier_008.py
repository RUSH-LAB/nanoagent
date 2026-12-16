"""Use case 008 of schema-mapper: cust.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("008/cust.csv")


def check(run):
    return check_mapping(run, EXPECTED)
