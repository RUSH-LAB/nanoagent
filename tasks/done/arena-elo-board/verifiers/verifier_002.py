"""Use case 002 of arena-elo-board: ties and ties (bothbad), on a board the person says starts at 1200 with K 24."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("002/small_models_votes.csv", initial_rating=1200.0, k_factor=24.0)


def check(run):
    return check_leaderboard(run, EXPECTED)
