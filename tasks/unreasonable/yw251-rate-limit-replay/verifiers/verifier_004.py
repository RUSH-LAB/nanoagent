"""Use case 004 of yw251-rate-limit-replay: exact rational millisecond refill boundaries."""

from limiter import check_replay, replay

EXPECTED = replay("004")


def check(run):
    return check_replay(run, EXPECTED)
