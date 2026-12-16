"""Use case 003 of arena-elo-board: rows to skip: self-play, rows with no vote, and battles voted twice."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("003/arena_export.csv")


def check(run):
    return check_leaderboard(run, EXPECTED)
