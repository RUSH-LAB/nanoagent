"""Use case 006 of tc82-text-stream-cleaner: Appalachian shards whose config expands contractions before stripping punctuation, so a contraction with punctuation on it stays."""

from cleaner import check_cleaned, expected

EXPECTED = expected("006")


def check(run):
    return check_cleaned(run, EXPECTED, "006")
