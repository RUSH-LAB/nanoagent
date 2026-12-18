"""Use case 004 of review-stocking-screen: robot vacuums, with reviews of the previous model year mixed in."""

from screen import check_screen, screen

EXPECTED = screen("004")


def check(run):
    return check_screen(run, EXPECTED)
