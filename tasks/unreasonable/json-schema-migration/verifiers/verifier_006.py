"""Use case 006 of json-schema-migration: a JSON export of two record versions, with old fields left over in some version 2 records."""

from migrate import check_file, expected, read_versions

EXPECTED = expected("006", "members_export.json", read=read_versions)


def check(run):
    return check_file(run, EXPECTED)
