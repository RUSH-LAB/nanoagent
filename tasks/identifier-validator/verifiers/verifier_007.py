"""Use case 007 of identifier-validator: a Dutch IBAN with a digit missing: wrong length, but the check digits it should carry still count."""

from identifiers import check_lines, lines

# What the message gives: the IBAN as written.
EXPECTED = lines("iban", "NL91 ABNA 0417 1643 0")


def check(run):
    return check_lines(run, EXPECTED)
