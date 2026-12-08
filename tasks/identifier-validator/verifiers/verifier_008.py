"""Use case 008 of identifier-validator: an old 10-digit ISBN checked as an ISBN-13."""

from identifiers import check_lines, lines

# What the message gives: the ISBN as written.
EXPECTED = lines("isbn13", "0-262-03384-4")


def check(run):
    return check_lines(run, EXPECTED)
