"""Use case 005 of bill-split: a dollar coupon spread over two shared items, no tax."""

from bill import check_answer, coupon, expected, line, receipt

BILL = receipt(
    ["Xavi", "Yan", "Zoe"],
    [line("tasting platter", "41.00", 1, "food", ["Xavi", "Yan", "Zoe"]),
     line("churros", "9.00", 1, "food", ["Yan", "Zoe"])],
    food_tax="0", alcohol_tax="0", tip="15",
    coupons=[coupon("amount", "10.00", ["tasting platter", "churros"])])
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
