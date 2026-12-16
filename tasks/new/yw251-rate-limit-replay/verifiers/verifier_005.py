"""Use case 005 of yw251-rate-limit-replay: rejected expensive calls preserve remaining bucket balance."""

from limiter import check_replay, replay

EXPECTED = replay("005")


def check(run):
    return check_replay(run, EXPECTED)
