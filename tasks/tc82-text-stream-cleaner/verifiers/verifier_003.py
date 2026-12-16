"""Use case 003 of tc82-text-stream-cleaner: Philly shards whose config strips punctuation before links and mentions, reported in the config's order."""

from cleaner import check_cleaned, expected

EXPECTED = expected("003")


def check(run):
    return check_cleaned(run, EXPECTED, "003")
