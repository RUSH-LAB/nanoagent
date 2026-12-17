"""Use case 001 of tc82-transcript-normalizer: the Atlanta Porch Talk session: Zoom, WhatsApp on Atlanta time and Discord."""

from timeline import check_merged, expected

EXPECTED = expected("001", "America/New_York")


def check(run):
    return check_merged(run, EXPECTED, "001")
