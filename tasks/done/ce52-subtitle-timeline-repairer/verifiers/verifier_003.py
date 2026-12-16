"""Use case 003 of ce52-subtitle-timeline-repairer: 400 ms later on a 15-second trailer, no gap."""

from srt import check_result, expected

EXPECTED = expected("003", "trailer_en.srt", offset_ms=400, duration_ms=15000, gap_ms=0)


def check(run):
    return check_result(run, EXPECTED)
