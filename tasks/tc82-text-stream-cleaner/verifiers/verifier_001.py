"""Use case 001 of tc82-text-stream-cleaner: three Atlanta shards through the full pipeline, with reposts, link-only and emoji-only posts dropped and protected contractions kept."""

from cleaner import check_cleaned, expected

EXPECTED = expected("001")


def check(run):
    return check_cleaned(run, EXPECTED, "001")
