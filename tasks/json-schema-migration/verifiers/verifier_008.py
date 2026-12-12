"""Use case 008 of json-schema-migration: a CSV export and a JSON Lines file of later edits, some of which clear a field."""

from migrate import check_file, expected, read_edited

EXPECTED = expected("008", "registrations.csv", "edits.jsonl", read=read_edited)


def check(run):
    return check_file(run, EXPECTED)
