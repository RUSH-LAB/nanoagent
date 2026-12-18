"""Use case 006 of review-stocking-screen: space heaters, with one defect rate at exactly 10.0% and another at 10.3%."""

from screen import check_screen, screen

EXPECTED = screen("006")


def check(run):
    return check_screen(run, EXPECTED)
