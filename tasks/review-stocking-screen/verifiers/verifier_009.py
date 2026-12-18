"""Use case 009 of review-stocking-screen: rice cookers, with one retailer's tester program and a tie on smoothed rating."""

from screen import check_screen, screen

EXPECTED = screen("009")


def check(run):
    return check_screen(run, EXPECTED)
