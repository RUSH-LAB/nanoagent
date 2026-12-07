"""Use case 001 of caption-writer: a clue true of mushroom_a.png and false of mushroom_b.png."""

from sprites import check_clue, expected

EXPECTED = expected("001", "mushroom_a.png", "mushroom_b.png")


def check(run):
    return check_clue(run, "001", "mushroom_a.png", "mushroom_b.png")
