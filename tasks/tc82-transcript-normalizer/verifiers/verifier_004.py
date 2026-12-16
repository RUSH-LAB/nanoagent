"""Use case 004 of tc82-transcript-normalizer: a WhatsApp chat and Discord across the night daylight saving starts, and a field transcript."""

from timeline import check_merged, expected

EXPECTED = expected("004", "America/Chicago")


def check(run):
    return check_merged(run, EXPECTED, "004")
