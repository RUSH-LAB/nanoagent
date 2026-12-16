"""Use case 006 of photo-editor: the edits that make slime_ice.png from slime.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "slime.png", "slime_ice.png"
EXPECTED = expected_edits("006", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "006", SPRITE, VARIANT)
