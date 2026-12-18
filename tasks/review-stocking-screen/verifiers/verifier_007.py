"""Use case 007 of review-stocking-screen: desk lamps, where the highest-rated has only 19 counted reviews."""

from screen import check_screen, screen

EXPECTED = screen("007")


def check(run):
    return check_screen(run, EXPECTED)
