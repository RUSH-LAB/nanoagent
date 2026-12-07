"""Use case 004 of json-schema-migration: a JSON Lines export with a postcode that has a space and a country of blanks."""

from migrate import check_file, expected

EXPECTED = expected("004", "signups.jsonl")


def check(run):
    return check_file(run, EXPECTED)
