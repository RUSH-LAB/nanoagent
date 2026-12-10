"""Use case 006 of schema-mapper: kunden_export.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("006/kunden_export.csv")


def check(run):
    return check_mapping(run, EXPECTED)
