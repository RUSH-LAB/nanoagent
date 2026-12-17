"""Use case 008 of yw251-rate-limit-replay: multi-tier client isolation and default_tier fallback."""

from limiter import check_replay, replay

EXPECTED = replay("008")


def check(run):
    return check_replay(run, EXPECTED)
