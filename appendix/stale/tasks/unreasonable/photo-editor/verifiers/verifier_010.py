"""Use case 010 of photo-editor: the edits that make goldfish_jump.png from fish.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "fish.png", "goldfish_jump.png"
EXPECTED = expected_edits("010", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "010", SPRITE, VARIANT)
