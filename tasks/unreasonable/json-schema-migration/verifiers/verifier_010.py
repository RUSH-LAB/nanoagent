"""Use case 010 of json-schema-migration: a JSON export of employers and their members, who take a missing postal code or country from them."""

from migrate import check_file, expected, read_employers

EXPECTED = expected("010", "workspace_export.json", read=read_employers)


def check(run):
    return check_file(run, EXPECTED)
