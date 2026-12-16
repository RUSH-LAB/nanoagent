"""Use case 010 of lsh-ast-shingler: an async script with async with, await, a starred generator argument and keyword arguments."""

from shingles import check_file, expected

EXPECTED = expected("010", "fetch_prices.py", 4)


def check(run):
    return check_file(run, EXPECTED)
