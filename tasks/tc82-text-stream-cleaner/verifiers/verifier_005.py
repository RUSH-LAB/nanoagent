"""Use case 005 of tc82-text-stream-cleaner: New Orleans shards whose config never normalizes curly apostrophes, so they split before expansion and stopwords."""

from cleaner import check_cleaned, expected

EXPECTED = expected("005")


def check(run):
    return check_cleaned(run, EXPECTED, "005")
