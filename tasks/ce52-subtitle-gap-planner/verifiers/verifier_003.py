"""Use case 003 of ce52-subtitle-gap-planner: lecture-04-intro.srt shifted, clipped and spaced as its prompt asks."""

from srt import check_repair, expected

NAME = 'lecture-04-intro.srt'
# What the prompt says: the shift in milliseconds, the video's length and the minimum gap between cues.
EXPECTED = expected("003", NAME, offset_ms=-400, duration_ms=27000, gap_ms=120)


def check(run):
    return check_repair(run, "003", NAME, EXPECTED)
