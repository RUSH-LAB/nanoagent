"""Use case 008 of review-stocking-screen: stand mixers, where no product qualifies."""

from screen import check_screen, screen

EXPECTED = screen("008")


def check(run):
    return check_screen(run, EXPECTED)
