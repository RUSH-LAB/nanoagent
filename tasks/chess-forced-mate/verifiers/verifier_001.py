"""Use case 001 of chess-forced-mate: 8/2pP2p1/pP2Q3/7N/1p6/2pk2pb/5P2/R3K2R w - - 0 1, searched to 4."""

from mate import check_mate

EXPECTED = {"mate_in": 2, "first_moves": ["a1d1", "d7d8q", "d7d8r", "h5f4"]}


def check(run):
    return check_mate(run, EXPECTED)
