"""Use case 007 of json-schema-migration: accounts, profiles and addresses in three JSON files whose ids are written three ways."""

from migrate import check_file, expected, read_linked

EXPECTED = expected("007", "accounts.json", "profiles.json", "addresses.json", read=read_linked)


def check(run):
    return check_file(run, EXPECTED)
