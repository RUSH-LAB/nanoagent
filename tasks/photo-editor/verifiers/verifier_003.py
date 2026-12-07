"""Use case 003 of photo-editor: the edits that make potion_alt.png from potion.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "potion.png", "potion_alt.png"
EXPECTED = expected_edits("003", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "003", SPRITE, VARIANT)
