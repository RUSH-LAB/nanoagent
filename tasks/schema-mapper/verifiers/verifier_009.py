"""Use case 009 of schema-mapper: socios.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("009/socios.csv")


def check(run):
    return check_mapping(run, EXPECTED)
