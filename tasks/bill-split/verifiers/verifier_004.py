"""Use case 004 of bill-split: the group treats one guest, and one guest had nothing."""

from bill import check_answer, expected, line, receipt

BILL = receipt(
    ["Ana", "Ben", "Cleo", "Dev", "Ivy"],
    [line("steak", "32.00", 1, "food", ["Ana"]),
     line("risotto", "24.00", 1, "food", ["Ben"]),
     line("bottle of red wine", "48.00", 1, "alcohol", ["Ana", "Ben", "Cleo"]),
     line("tiramisu", "9.00", 1, "food", ["Cleo", "Dev"])],
    food_tax="8.25", alcohol_tax="10", tip="18", treat=["Cleo"])
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
