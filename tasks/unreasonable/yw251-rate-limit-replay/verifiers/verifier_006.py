"""Use case 006 of yw251-rate-limit-replay: OPTIONS preflight and exempt routes never consume or initialize buckets."""

from limiter import check_replay, replay

EXPECTED = replay("006")


def check(run):
    return check_replay(run, EXPECTED)
