"""Use case 002 of ce52-subtitle-gap-planner: harbour_lights_trailer.srt shifted, clipped and spaced as its prompt asks."""

from srt import check_repair, expected

NAME = 'harbour_lights_trailer.srt'
# What the prompt says: the shift in milliseconds, the video's length and the minimum gap between cues.
EXPECTED = expected("002", NAME, offset_ms=2300, duration_ms=18000, gap_ms=80)


def check(run):
    return check_repair(run, "002", NAME, EXPECTED)
