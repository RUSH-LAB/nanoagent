"""Use case 005 of caption-writer: a clue true of tree_summer.png and false of tree_apple.png."""

from sprites import check_clue, expected

EXPECTED = expected("005", "tree_summer.png", "tree_apple.png")


def check(run):
    return check_clue(run, "005", "tree_summer.png", "tree_apple.png")
