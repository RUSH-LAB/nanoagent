"""Use case 010 of review-stocking-screen: coffee grinders, four products with every rule, a spam group, a boundary and a tie."""

from screen import check_screen, screen

EXPECTED = screen("010")


def check(run):
    return check_screen(run, EXPECTED)
