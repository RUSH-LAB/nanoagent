"""Use case 007 of tc82-transcript-normalizer: a WhatsApp chat across the end of daylight saving, with noon and midnight times, a poem over several lines and a member off the roster."""

from timeline import check_merged, expected

EXPECTED = expected("007", "America/New_York")


def check(run):
    return check_merged(run, EXPECTED, "007")
