"""Use case 010 of schema-mapper: export_clients.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("010/export_clients.csv")


def check(run):
    return check_mapping(run, EXPECTED)
