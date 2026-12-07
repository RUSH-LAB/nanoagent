"""Use case 002 of caption-writer: a clue true of cat_night.png and false of cat_firefly.png."""

from sprites import check_clue, expected

EXPECTED = expected("002", "cat_night.png", "cat_firefly.png")


def check(run):
    return check_clue(run, "002", "cat_night.png", "cat_firefly.png")
