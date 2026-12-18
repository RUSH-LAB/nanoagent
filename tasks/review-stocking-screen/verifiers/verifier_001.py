"""Use case 001 of review-stocking-screen: air fryers, with unverified and incentivized reviews to leave out."""

from screen import check_screen, screen

EXPECTED = screen("001")


def check(run):
    return check_screen(run, EXPECTED)
