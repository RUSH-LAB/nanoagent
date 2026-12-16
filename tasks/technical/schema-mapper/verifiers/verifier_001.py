"""Use case 001 of schema-mapper: customers_export.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("001/customers_export.csv")


def check(run):
    return check_mapping(run, EXPECTED)
