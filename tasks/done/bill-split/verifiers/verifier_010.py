"""Use case 010 of bill-split: a seven-person team dinner, food and liquor at the rates the receipt prints, pitchers
shared by five, and the new hire treated."""

from bill import check_answer, expected, receipt
from emailed import body, lines, percent

TEXT = body("010/Foundry Ale House receipt.eml")
EVERYONE = ["Marisol", "Kwame", "Ingrid", "Tobias", "Yuki", "Ravi", "Delphine"]
# Who had each line, and its kind, as the prompt tells it.
WHO = {
    "Soft Pretzel": ("food", EVERYONE),
    "Wings 2 lb": ("food", ["Kwame", "Tobias", "Ravi"]),
    "Caesar Salad": ("food", ["Ingrid"]),
    "Fish & Chips": ("food", ["Yuki", "Delphine"]),
    "Brisket Sandwich": ("food", ["Tobias"]),
    "Veggie Burger": ("food", ["Marisol"]),
    "Steak Salad": ("food", ["Ravi"]),
    "Mac & Cheese": ("food", ["Kwame"]),
    "Brownie Sundae": ("food", ["Yuki", "Delphine"]),
    "Pitcher House IPA": ("alcohol", ["Kwame", "Tobias", "Ravi", "Marisol", "Delphine"]),
    "Rose glass": ("alcohol", ["Ingrid", "Yuki"]),
}
BILL = receipt(EVERYONE, lines(TEXT, WHO), food_tax=percent(TEXT, "Tax", " (food)"),
               alcohol_tax=percent(TEXT, "Tax", " (liquor)"),
               tip="22", treat=["Delphine"])
EXPECTED = expected(BILL)


def check(run):
    return check_answer(run, EXPECTED)
