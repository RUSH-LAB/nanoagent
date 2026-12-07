"""Use case 001 of json-schema-migration: a CSV export with stray spaces, odd capitals and a blank country."""

from migrate import check_file, expected

EXPECTED = expected("001", "legacy_users.csv")


def check(run):
    return check_file(run, EXPECTED)
