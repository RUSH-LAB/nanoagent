"""Use case 007 of bill-split: a bar tab and a dinner check to combine, food and liquor taxed at the rates the
receipts print, someone who only came to dinner, and a birthday guest the others treat."""

from bill import check_answer, expected, receipt
from emailed import body, lines, percent

BAR = body("007/Receipt from Halyard - bar.eml")
DINNER = body("007/Receipt from Halyard - dinner.eml")
EVERYONE = ["Beatriz", "Callum", "Noor", "Priyanka", "Theo"]
AT_THE_BAR = ["Beatriz", "Callum", "Noor", "Priyanka"]
# Who had each line, and its kind, as the prompt tells it.
BAR_WHO = {
    "Espresso Martini": ("alcohol", ["Noor", "Priyanka"]),
    "Draft Pilsner": ("alcohol", ["Callum"]),
    "Albarino glass": ("alcohol", ["Beatriz"]),
    "Marinated Olives": ("food", AT_THE_BAR),
}
DINNER_WHO = {
    "Charred Octopus": ("food", EVERYONE),
    "Smash Burger": ("food", ["Callum"]),
    "Seared Scallops": ("food", ["Noor"]),
    "Half Roast Chicken": ("food", ["Theo"]),
    "Ricotta Gnocchi": ("food", ["Priyanka"]),
    "Steak Frites": ("food", ["Beatriz"]),
    "Prosecco btl": ("alcohol", EVERYONE),
    "Chocolate Torte": ("food", EVERYONE),
}
RATES = [(percent(text, "Tax"), percent(text, "Liquor Tax")) for text in (BAR, DINNER)]
if RATES[0] != RATES[1]:
    raise ValueError(f"the two receipts print different tax rates: {RATES}")
BILL = receipt(EVERYONE, lines(BAR, BAR_WHO) + lines(DINNER, DINNER_WHO),
               food_tax=RATES[0][0], alcohol_tax=RATES[0][1], tip="20", treat=["Noor"])
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
