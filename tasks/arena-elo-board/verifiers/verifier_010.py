"""Use case 010 of arena-elo-board: 24-row weekend bakeoff mixing all skip rules, 1400 start and K=12."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("010/weekend_bakeoff.csv", initial_rating=1400.0, k_factor=12.0)


def check(run):
    return check_leaderboard(run, EXPECTED)
