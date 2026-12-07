"""Use case 005 of ce52-subtitle-gap-planner: pilot_cold_open.srt shifted, clipped and spaced as its prompt asks."""

from srt import check_repair, expected

NAME = 'pilot_cold_open.srt'
# What the prompt says: the shift in milliseconds, the video's length and the minimum gap between cues.
EXPECTED = expected("005", NAME, offset_ms=-2500, duration_ms=2850000, gap_ms=100)


def check(run):
    return check_repair(run, "005", NAME, EXPECTED)
