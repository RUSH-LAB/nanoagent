"""Use case 006 of tc82-transcript-normalizer: an evening in Los Angeles whose Zoom start, in UTC, falls on the next day, with a room account off the roster."""

from timeline import check_merged, expected

EXPECTED = expected("006")


def check(run):
    return check_merged(run, EXPECTED, "006")
