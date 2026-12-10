"""Use case 005 of schema-mapper: clientes.csv, mapped from its own headers and values."""

from mapping import check_mapping, expected

EXPECTED = expected("005/clientes.csv")


def check(run):
    return check_mapping(run, EXPECTED)
