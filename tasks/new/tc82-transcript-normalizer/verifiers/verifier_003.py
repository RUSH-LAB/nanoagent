"""Use case 003 of tc82-transcript-normalizer: two overlapping Discord exports and a WhatsApp chat with continued messages."""

from timeline import check_merged, expected

EXPECTED = expected("003", "America/Chicago")


def check(run):
    return check_merged(run, EXPECTED, "003")
