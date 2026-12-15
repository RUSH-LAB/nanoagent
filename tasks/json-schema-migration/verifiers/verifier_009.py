"""Use case 009 of json-schema-migration: a JSON export with US postal codes turned into numbers and ids too long for a floating-point number."""

from migrate import check_file, expected

EXPECTED = expected("009", "food_bank_users.json")


def check(run):
    return check_file(run, EXPECTED)
