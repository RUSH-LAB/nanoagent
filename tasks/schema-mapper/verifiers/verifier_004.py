"""Use case 004 of schema-mapper: export_2025.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("004/export_2025.csv")


def check(run):
    return check_mapping(run, EXPECTED)
