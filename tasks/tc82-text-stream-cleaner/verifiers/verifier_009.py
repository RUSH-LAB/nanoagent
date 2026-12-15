"""Use case 009 of tc82-text-stream-cleaner: Boston shards reported newest first, with no lowercasing, padded upper-case word lists and a reduction of exactly 56.25%."""

from cleaner import check_cleaned, expected

EXPECTED = expected("009")


def check(run):
    return check_cleaned(run, EXPECTED, "009")
