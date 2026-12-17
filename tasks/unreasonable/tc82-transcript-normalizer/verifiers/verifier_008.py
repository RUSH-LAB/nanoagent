"""Use case 008 of tc82-transcript-normalizer: two Zoom calls with cues past the hour and an unattributed cue, a field transcript and WhatsApp on Denver time."""

from timeline import check_merged, expected

EXPECTED = expected("008", "America/Denver")


def check(run):
    return check_merged(run, EXPECTED, "008")
