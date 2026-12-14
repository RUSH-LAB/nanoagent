"""Use case 001 of yw251-rate-limit-replay: basic burst, rejection, and refill recovery."""

from limiter import check_replay, replay

EXPECTED = replay("001")


def check(run):
    return check_replay(run, EXPECTED)
