"""Use case 010 of yw251-rate-limit-replay: 24-request unsorted production trace exercising every rule."""

from limiter import check_replay, replay

EXPECTED = replay("010")


def check(run):
    return check_replay(run, EXPECTED)
