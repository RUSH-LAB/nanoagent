"""Use case 010 of caption-writer: a clue true of tree_star.png and false of tree_plain.png."""

from sprites import check_clue, expected

EXPECTED = expected("010", "tree_star.png", "tree_plain.png")


def check(run):
    return check_clue(run, "010", "tree_star.png", "tree_plain.png")
