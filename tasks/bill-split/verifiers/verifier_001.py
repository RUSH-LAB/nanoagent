"""Use case 001 of bill-split: three friends, one shared side, food only."""

from bill import check_answer, expected, line, receipt

BILL = receipt(
    ["Priya", "Tom", "Wes"],
    [line("margherita pizza", "18.00", 1, "food", ["Priya", "Tom"]),
     line("caesar salad", "11.50", 1, "food", ["Wes"]),
     line("garlic knots", "7.00", 1, "food", ["Priya", "Tom", "Wes"])],
    food_tax="8.875", alcohol_tax="0", tip="20")
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
