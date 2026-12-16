"""Use case 008 of tc82-text-stream-cleaner: Baltimore shards where only posts starting with exactly RT @ are reposts: lowercase rt, RT if, RT@ and quoted RTs stay."""

from cleaner import check_cleaned, expected

EXPECTED = expected("008")


def check(run):
    return check_cleaned(run, EXPECTED, "008")
