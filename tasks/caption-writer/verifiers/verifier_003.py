"""Use case 003 of caption-writer: a clue true of rocket_2.png and false of rocket_3.png."""

from sprites import check_clue, expected

EXPECTED = expected("003", "rocket_2.png", "rocket_3.png")


def check(run):
    return check_clue(run, "003", "rocket_2.png", "rocket_3.png")
