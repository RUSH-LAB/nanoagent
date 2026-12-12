"""Use case 007 of caption-writer: a clue true of die_five.png and false of die_four.png."""

from sprites import check_clue, expected

EXPECTED = expected("007", "die_five.png", "die_four.png")


def check(run):
    return check_clue(run, "007", "die_five.png", "die_four.png")
