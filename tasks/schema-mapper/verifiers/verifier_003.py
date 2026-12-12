"""Use case 003 of schema-mapper: kunden.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("003/kunden.csv")


def check(run):
    return check_mapping(run, EXPECTED)
