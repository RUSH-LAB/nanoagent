"""Use case 001 of chess-forced-mate: the prompt's position, searched to 4, since it names no limit."""

from mate import check_mate, solve

EXPECTED = solve("8/2pP2p1/pP2Q3/7N/1p6/2pk2pb/5P2/R3K2R w - - 0 1", 4)


def check(run):
    return check_mate(run, EXPECTED)
