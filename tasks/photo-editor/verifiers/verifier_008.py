"""Use case 008 of photo-editor: the edits that make bat_hanging.png from bat.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "bat.png", "bat_hanging.png"
EXPECTED = expected_edits("008", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "008", SPRITE, VARIANT)
