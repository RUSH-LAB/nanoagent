"""Use case 006 of av-linear-solver: four cafe items priced from the attached spreadsheet of orders and card charges."""

from linear import answer, check_answer
from sheet import facts

NAMES = ["flat white", "muffin", "toastie", "smoothie"]
A, B = facts("files/006/team_coffee_orders_nov.csv", ["Flat white", "Blueberry muffin", "Ham and cheese toastie", "Mango smoothie"], "Card charge")
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
