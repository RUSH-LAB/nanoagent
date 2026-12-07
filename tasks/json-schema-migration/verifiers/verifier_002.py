"""Use case 002 of json-schema-migration: a JSON export with a tab in a name and an active value of Y."""

from migrate import check_file, expected

EXPECTED = expected("002", "export.json")


def check(run):
    return check_file(run, EXPECTED)
