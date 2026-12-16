"""Use case 008 of bill-split: everything shared four ways, so the leftover cents tie and go in A to Z order."""

from bill import check_answer, expected, receipt
from emailed import body, items, lines, percent

TEXT = body("008/Your Red Lantern Hot Pot receipt.eml")
EVERYONE = ["Zhou", "Abby", "Mateo", "Ines"]
# Everyone shared every line, as the prompt tells it; nothing on it is alcohol.
WHO = {name: ("food", EVERYONE) for _, name, _ in items(TEXT)}
TAX = percent(TEXT, "Tax")
BILL = receipt(EVERYONE, lines(TEXT, WHO), food_tax=TAX, alcohol_tax="0", tip="18")
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
