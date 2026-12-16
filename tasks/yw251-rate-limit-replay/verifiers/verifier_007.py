"""Use case 007 of yw251-rate-limit-replay: long idle gap clamped to capacity ceiling."""

from limiter import check_replay, replay

EXPECTED = replay("007")


def check(run):
    return check_replay(run, EXPECTED)
