"""Use case 009 of arena-elo-board: cyclic upsets sensitive to timestamp order, triple duplicate battle_id, invalid winner."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("009/upset_chain.csv")


def check(run):
    return check_leaderboard(run, EXPECTED)
