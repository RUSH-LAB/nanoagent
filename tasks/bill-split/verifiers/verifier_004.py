"""Use case 004 of bill-split: the group treats one guest, and one guest had nothing."""

from bill import check_answer, expected, line, receipt

BILL = receipt(
    ["Ana", "Hannah", "Rosa", "Kenji", "Mei"],
    [line("steak", "32.00", 1, "food", ["Ana"]),
     line("risotto", "24.00", 1, "food", ["Hannah"]),
     line("bottle of red wine", "48.00", 1, "alcohol", ["Ana", "Hannah", "Rosa"]),
     line("tiramisu", "9.00", 1, "food", ["Rosa", "Kenji"])],
    food_tax="8.25", alcohol_tax="10", tip="18", treat=["Rosa"])
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
