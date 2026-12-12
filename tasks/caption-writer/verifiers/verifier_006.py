"""Use case 006 of caption-writer: a clue true of good_apple.png and false of wormy_apple.png."""

from sprites import check_clue, expected

EXPECTED = expected("006", "good_apple.png", "wormy_apple.png")


def check(run):
    return check_clue(run, "006", "good_apple.png", "wormy_apple.png")
