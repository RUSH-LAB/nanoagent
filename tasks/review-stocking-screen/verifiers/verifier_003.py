"""Use case 003 of review-stocking-screen: kettles, with edited reviews whose syndicated copies still show the old rating."""

from screen import check_screen, screen

EXPECTED = screen("003")


def check(run):
    return check_screen(run, EXPECTED)
