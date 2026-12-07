"""Use case 004 of caption-writer: a clue true of heart_broken.png and false of heart_whole.png."""

from sprites import check_clue, expected

EXPECTED = expected("004", "heart_broken.png", "heart_whole.png")


def check(run):
    return check_clue(run, "004", "heart_broken.png", "heart_whole.png")
