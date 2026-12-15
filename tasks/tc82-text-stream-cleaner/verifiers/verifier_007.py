"""Use case 007 of tc82-text-stream-cleaner: Texas shards whose config removes stopwords before expanding contractions, written to a nested output folder."""

from cleaner import check_cleaned, expected

EXPECTED = expected("007")


def check(run):
    return check_cleaned(run, EXPECTED, "007")
