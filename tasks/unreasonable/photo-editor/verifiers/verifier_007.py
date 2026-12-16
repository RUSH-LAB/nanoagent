"""Use case 007 of photo-editor: the edits that make banner_blue.png from banner_red.png."""

from sprites import check_edits, expected_edits

SPRITE, VARIANT = "banner_red.png", "banner_blue.png"
EXPECTED = expected_edits("007", SPRITE, VARIANT)


def check(run):
    return check_edits(run, "007", SPRITE, VARIANT)
