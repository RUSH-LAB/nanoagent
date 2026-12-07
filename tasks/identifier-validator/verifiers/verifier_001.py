"""Use case 001 of identifier-validator: an IBAN written with hyphens, which stay as characters."""

from identifiers import check_lines, lines

# What the message gives: the IBAN as written.
EXPECTED = lines("iban", "DE77-3705-0198-1904-2873-15")


def check(run):
    return check_lines(run, EXPECTED)
