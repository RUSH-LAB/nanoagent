"""Use case 005 of review-stocking-screen: earbuds, where a spam group decides the answer and two near-identical reviews are not spam."""

from screen import check_screen, screen

EXPECTED = screen("005")


def check(run):
    return check_screen(run, EXPECTED)
