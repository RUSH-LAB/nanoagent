"""Use case 009 of photo-editor: the edits that make hammer_gold_floor.png from hammer.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "hammer.png", "hammer_gold_floor.png"
EXPECTED = expected_edits("009", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "009", SPRITE, VARIANT)
