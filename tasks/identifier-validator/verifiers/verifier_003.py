"""Use case 003 of identifier-validator: a UK IBAN one digit short, whose check digits still follow from the country."""

from identifiers import check_lines, lines

# What the message gives: the IBAN as written.
EXPECTED = lines("iban", "gb56 barc 2032 5373 8491 0")


def check(run):
    return check_lines(run, EXPECTED)
