"""Use case 003 of yw251-rate-limit-replay: duplicate req_id retries after allowed, rejected, and exempt requests."""

from limiter import check_replay, replay

EXPECTED = replay("003")


def check(run):
    return check_replay(run, EXPECTED)
