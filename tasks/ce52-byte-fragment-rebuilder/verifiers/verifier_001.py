"""Use case 001 of ce52-byte-fragment-rebuilder: a cut-short part whose tail a retry covers: complete."""

import download

NAME = "orders_2025.csv"
EXPECTED = download.expected_result("001", NAME)


def check(run):
    return download.check(run, EXPECTED, NAME, "001")
