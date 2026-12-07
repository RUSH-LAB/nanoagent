"""Use case 004 of photo-editor: the edits that make leaf_autumn.png from leaf.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "leaf.png", "leaf_autumn.png"
EXPECTED = expected_edits("004", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "004", SPRITE, VARIANT)
