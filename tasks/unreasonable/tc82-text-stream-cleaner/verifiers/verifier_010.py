"""Use case 010 of tc82-text-stream-cleaner: four Bay Area shards with unhash before strip_hashtags, upper-case HTTPS links, a bare www link and reposts kept."""

from cleaner import check_cleaned, expected

EXPECTED = expected("010")


def check(run):
    return check_cleaned(run, EXPECTED, "010")
