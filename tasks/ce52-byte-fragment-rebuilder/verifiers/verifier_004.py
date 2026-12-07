"""Use case 004 of ce52-byte-fragment-rebuilder: three parts overlap, one of them corrupted: conflict."""

import download

NAME = "survey_responses.csv"
EXPECTED = download.expected_result("004", NAME)


def check(run):
    return download.check(run, EXPECTED, NAME, "004")
