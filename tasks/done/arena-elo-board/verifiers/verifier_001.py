"""Use case 001 of arena-elo-board: a clean week of votes at the default rating and K."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("001/votes.csv")


def check(run):
    return check_leaderboard(run, EXPECTED)
