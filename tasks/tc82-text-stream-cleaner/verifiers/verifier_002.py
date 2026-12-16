"""Use case 002 of tc82-text-stream-cleaner: two Pittsburgh shards with an older shard the config leaves out, hashtags dropped whole, reposts kept and no expansion."""

from cleaner import check_cleaned, expected

EXPECTED = expected("002")


def check(run):
    return check_cleaned(run, EXPECTED, "002")
