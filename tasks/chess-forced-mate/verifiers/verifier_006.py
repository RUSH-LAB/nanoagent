"""Use case 006 of chess-forced-mate: White still has queenside castling rights, searched to 1."""

from mate import check_mate, solve

EXPECTED = solve("8/8/8/7B/2ppp3/3k4/1P3P2/R3K3 w Q - 0 1", 1)


def check(run):
    return check_mate(run, EXPECTED)
