"""Use case 004 of tc82-text-stream-cleaner: Chicago shards with a capture that wrote no posts and a shard where every post is dropped."""

from cleaner import check_cleaned, expected

EXPECTED = expected("004")


def check(run):
    return check_cleaned(run, EXPECTED, "004")
