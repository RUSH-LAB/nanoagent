"""Use case 010 of tc82-transcript-normalizer: one WhatsApp group exported from two phones that name people differently, and a field transcript."""

from timeline import check_merged, expected

EXPECTED = expected("010", "America/Chicago")


def check(run):
    return check_merged(run, EXPECTED, "010")
