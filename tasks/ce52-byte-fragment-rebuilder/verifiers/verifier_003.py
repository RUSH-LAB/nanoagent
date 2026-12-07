"""Use case 003 of ce52-byte-fragment-rebuilder: the server's copy changed mid-download, and a range is missing: conflict."""

import download

NAME = "inventory_export.csv"
EXPECTED = download.expected_result("003", NAME)


def check(run):
    return download.check(run, EXPECTED, NAME, "003")
