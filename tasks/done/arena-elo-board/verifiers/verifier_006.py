"""Use case 006 of arena-elo-board: earlier skipped row claims a duplicated battle_id after sorting, plus skipped-only model."""

from arena import check_leaderboard, leaderboard

EXPECTED = leaderboard("006/coding_arena_votes.csv")


def check(run):
    return check_leaderboard(run, EXPECTED)
