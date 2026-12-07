"""Use case 005 of ce52-byte-fragment-rebuilder: an empty part and its retry, and a last part short of the end: incomplete."""

import download

NAME = "access_2025-11-30.log"
EXPECTED = download.expected_result("005", NAME)


def check(run):
    return download.check(run, EXPECTED, NAME, "005")
