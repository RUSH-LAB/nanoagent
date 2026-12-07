"""Use case 002 of identifier-validator: an ISBN whose last digit is off."""

from identifiers import check_lines, lines

# What the message gives: the ISBN as written.
EXPECTED = lines("isbn13", "978-0-306-40615-8")


def check(run):
    return check_lines(run, EXPECTED)
