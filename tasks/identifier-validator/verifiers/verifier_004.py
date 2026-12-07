"""Use case 004 of identifier-validator: a magazine's 977 barcode, which is 13 digits but not an ISBN."""

from identifiers import check_lines, lines

# What the message gives: the ISBN as written.
EXPECTED = lines("isbn13", "977-0317-8471-02")


def check(run):
    return check_lines(run, EXPECTED)
