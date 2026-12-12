"""Use case 009 of caption-writer: a clue true of fish_left.png and false of fish_right.png."""

from sprites import check_clue, expected

EXPECTED = expected("009", "fish_left.png", "fish_right.png")


def check(run):
    return check_clue(run, "009", "fish_left.png", "fish_right.png")
