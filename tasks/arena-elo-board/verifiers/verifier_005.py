"""Use case 005 of arena-elo-board: equal ratings, placed by name with no shared places."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("005/pilot_votes.csv")


def check(run):
    return check_leaderboard(run, EXPECTED)
