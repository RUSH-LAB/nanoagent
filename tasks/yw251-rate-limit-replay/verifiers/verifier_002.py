"""Use case 002 of yw251-rate-limit-replay: unsorted multi-worker log and equal-timestamp stable tie-break."""

from limiter import check_replay, replay

EXPECTED = replay("002")


def check(run):
    return check_replay(run, EXPECTED)
