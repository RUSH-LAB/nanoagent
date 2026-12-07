"""Use case 002 of ce52-byte-fragment-rebuilder: a cut-short part and a range never fetched: incomplete."""

import download

NAME = "sensor_log_march.csv"
EXPECTED = download.expected_result("002", NAME)


def check(run):
    return download.check(run, EXPECTED, NAME, "002")
