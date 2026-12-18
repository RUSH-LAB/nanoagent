"""Use case 002 of review-stocking-screen: blenders, whose variants share one pool of reviews and whose retailers syndicate copies."""

from screen import check_screen, screen

EXPECTED = screen("002")


def check(run):
    return check_screen(run, EXPECTED)
