"""Use case 002 of schema-mapper: crm_dump.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("002/crm_dump.csv")


def check(run):
    return check_mapping(run, EXPECTED)
