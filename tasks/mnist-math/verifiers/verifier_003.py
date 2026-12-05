"""Use case 003 of mnist-math."""

from answer import check_answer, solve

# The digits each image was drawn from, cell by cell, in the order the prompt names the images.
DIGITS = [
    "53", "87", "41", "76", "57", "68", "74", "78", "89", "53",
    "91", "83", "48", "58", "42", "98", "86", "48", "86", "99",
    "56", "84", "45", "79", "67", "91", "94", "85", "96", "60",
    "94", "72", "56", "70", "70", "45", "98", "76", "86", "99",
    "66", "74", "70", "85", "56", "70", "62", "84", "79", "85",
    "61", "68", "54", "57", "52", "83", "60", "64", "86", "98",
    "83", "68", "44", "73", "63", "98", "64", "50", "85", "92",
    "88", "68", "97", "48", "56", "60", "56", "46", "47", "52",
]
EXPECTED = solve("average", DIGITS)


def check(run):
    return check_answer(run, EXPECTED)
