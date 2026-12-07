"""Use case 003 of bill-split: a dollar voucher worth more than the only item it covers."""

from bill import check_answer, coupon, expected, line, receipt

BILL = receipt(
    ["Jo", "Kim"],
    [line("dumplings", "4.50", 2, "food", ["Jo", "Kim"]),
     line("bubble tea", "5.25", 2, "food", ["Kim"])],
    food_tax="5", alcohol_tax="0", tip="10",
    coupons=[coupon("amount", "15.00", ["dumplings"])])
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
