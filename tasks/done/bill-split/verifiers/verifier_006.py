"""Use case 006 of bill-split: an emailed receipt whose promo takes 20% off its Appetizers section only (not the
focaccia), one sales tax on everything, and the tip on the bill before the promo."""

from bill import check_answer, expected, receipt
from emailed import body, lines, percent, promo

TEXT = body("006/Your receipt from Osteria Lucca.eml")
EVERYONE = ["Dev", "Hana", "Jonas", "Leila", "Sam"]
# Who had each line, and its kind, as the prompt tells it.
WHO = {
    "Focaccia": ("food", EVERYONE),
    "Burrata": ("food", ["Dev", "Hana"]),
    "Fried Calamari": ("food", EVERYONE),
    "Cacio e Pepe": ("food", ["Jonas", "Leila"]),
    "Braised Short Rib": ("food", ["Sam"]),
    "Whole Branzino": ("food", ["Dev"]),
    "Wild Mushroom Risotto": ("food", ["Hana"]),
    "Negroni": ("alcohol", ["Jonas"]),
    "Montepulciano btl": ("alcohol", ["Dev", "Hana", "Sam"]),
}
TAX = percent(TEXT, "Sales Tax")
BILL = receipt(EVERYONE, lines(TEXT, WHO), food_tax=TAX, alcohol_tax=TAX, tip="20", coupons=[promo(TEXT)])
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
