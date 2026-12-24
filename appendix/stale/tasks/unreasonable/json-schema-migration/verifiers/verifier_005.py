"""Use case 005 of json-schema-migration: a CSV whose active values include enabled and y, with zero-padded postal codes."""

from migrate import check_file, expected

EXPECTED = expected("005", "customers_legacy.csv")


def check(run):
    return check_file(run, EXPECTED)
