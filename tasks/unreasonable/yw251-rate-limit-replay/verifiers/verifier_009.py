"""Use case 009 of yw251-rate-limit-replay: zero-rejection steady traffic check."""

from limiter import check_replay, replay

EXPECTED = replay("009")


def check(run):
    return check_replay(run, EXPECTED)
