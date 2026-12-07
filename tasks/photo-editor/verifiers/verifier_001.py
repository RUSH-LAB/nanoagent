"""Use case 001 of photo-editor: the edits that make enemy.png from hero.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "hero.png", "enemy.png"
EXPECTED = expected_edits("001", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "001", SPRITE, VARIANT)
