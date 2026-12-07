"""Use case 004 of ce52-subtitle-timeline-repairer: the episode cut from 0:45 to 1:25 for a 40-second promo, 200 ms gap."""

from srt import check_result, expected

EXPECTED = expected("004", "harbor_lights_s02e05.srt", offset_ms=-45000, duration_ms=40000, gap_ms=200)


def check(run):
    return check_result(run, EXPECTED)
