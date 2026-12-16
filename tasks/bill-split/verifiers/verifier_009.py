"""Use case 009 of bill-split: a $30 voucher spread over the flights and the cheese board in proportion to their
cost, and a friend who had nothing and owes $0.00."""

from bill import check_answer, coupon, expected, receipt
from emailed import body, lines, percent

TEXT = body("009/Receipt - Cellar Door Wine Bar.eml")
EVERYONE = ["Ruth", "Omar", "Bea", "Gus"]
# Who had each line, and its kind, as the prompt tells it; Gus had nothing.
WHO = {
    "Northwest Red Flight": ("alcohol", ["Ruth", "Omar"]),
    "Cheese & Charcuterie": ("food", ["Ruth", "Omar", "Bea"]),
    "Pinot Noir glass": ("alcohol", ["Bea"]),
    "Riesling glass": ("alcohol", ["Bea"]),
    "Truffle Fries": ("food", ["Ruth", "Omar", "Bea"]),
}
TAX = percent(TEXT, "Sales Tax")
BILL = receipt(EVERYONE, lines(TEXT, WHO), food_tax=TAX, alcohol_tax=TAX, tip="20",
               coupons=[coupon("amount", "30", ["Northwest Red Flight", "Cheese & Charcuterie"])])
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
