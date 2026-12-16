"""Use case 005 of tc82-transcript-normalizer: aliases on one platform winning over aliases on every platform, a guest off the roster, a cue at .999 seconds."""

from timeline import check_merged, expected

EXPECTED = expected("005", "America/Chicago")


def check(run):
    return check_merged(run, EXPECTED, "005")
