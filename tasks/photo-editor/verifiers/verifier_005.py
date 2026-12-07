"""Use case 005 of photo-editor: the edits that make mushroom_cave.png from mushroom.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "mushroom.png", "mushroom_cave.png"
EXPECTED = expected_edits("005", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "005", SPRITE, VARIANT)
