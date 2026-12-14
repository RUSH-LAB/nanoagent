"""Use case 007 of arena-elo-board: frequent tie (bothbad), unrecognized winner string, custom K=40."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("007/bothbad_session.csv", k_factor=40.0)


def check(run):
    return check_leaderboard(run, EXPECTED)
