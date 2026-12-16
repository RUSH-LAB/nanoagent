"""Use case 002 of bill-split: a percent coupon on two items, beer at its own tax, and someone who had nothing."""

from bill import check_answer, coupon, expected, line, receipt

BILL = receipt(
    ["Marcus", "Lena", "Tariq", "Owen"],
    [line("nachos", "12.00", 1, "food", ["Marcus", "Lena", "Tariq"]),
     line("IPA", "7.50", 3, "alcohol", ["Marcus", "Lena"]),
     line("burger", "15.00", 1, "food", ["Tariq"])],
    food_tax="6", alcohol_tax="9.5", tip="18",
    coupons=[coupon("percent", "25", ["nachos", "burger"])])
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
