"""Use case 006 of identifier-validator: a valid French IBAN typed in lower case with spaces."""

from identifiers import check_lines, lines

# What the message gives: the IBAN as written.
EXPECTED = lines("iban", "fr76 3000 6000 0112 3456 7890 189")


def check(run):
    return check_lines(run, EXPECTED)
