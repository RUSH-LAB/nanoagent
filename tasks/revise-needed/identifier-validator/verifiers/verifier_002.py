"""Use case 002 of identifier-validator: a real ISBN with two digits swapped, so its check digit is off."""

from identifiers import check_lines, lines

# What the message gives: the ISBN as written.
EXPECTED = lines("isbn13", "978-1-285-71455-0")


def check(run):
    return check_lines(run, EXPECTED)
