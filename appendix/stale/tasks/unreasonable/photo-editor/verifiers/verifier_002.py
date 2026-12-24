"""Use case 002 of photo-editor: the edits that make key_side.png from key.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "key.png", "key_side.png"
EXPECTED = expected_edits("002", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "002", SPRITE, VARIANT)
