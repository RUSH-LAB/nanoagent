"""Use case 003 of json-schema-migration: a JSON export from the Polish, Danish and Chinese sites."""

from migrate import check_file, expected

EXPECTED = expected("003", "users_export.json")


def check(run):
    return check_file(run, EXPECTED)
