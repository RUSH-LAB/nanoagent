"""Use case 008 of arena-elo-board: three regional exports out of order, 1600/K=20, self-play-only model, exact rating tie."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("008/regional_merge.csv", initial_rating=1600.0, k_factor=20.0)


def check(run):
    return check_leaderboard(run, EXPECTED)
