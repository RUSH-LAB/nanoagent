"""Use case 008 of caption-writer: a clue true of frog_plain.png and false of frog_prince.png."""

from sprites import check_clue, expected

EXPECTED = expected("008", "frog_plain.png", "frog_prince.png")


def check(run):
    return check_clue(run, "008", "frog_plain.png", "frog_prince.png")
