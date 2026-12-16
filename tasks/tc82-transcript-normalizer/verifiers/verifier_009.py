"""Use case 009 of tc82-transcript-normalizer: a Discord export with London offsets, quoted lines over two rows, a damaged date and lowercase aliases in a field transcript."""

from timeline import check_merged, expected

EXPECTED = expected("009")


def check(run):
    return check_merged(run, EXPECTED, "009")
