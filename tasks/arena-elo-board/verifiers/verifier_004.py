"""Use case 004 of arena-elo-board: two servers' exports joined, so out of time order, on a board at 1500 with K 16."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("004/all_votes.csv", initial_rating=1500.0, k_factor=16.0)


def check(run):
    return check_leaderboard(run, EXPECTED)
