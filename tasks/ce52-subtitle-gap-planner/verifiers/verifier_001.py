"""Use case 001 of ce52-subtitle-gap-planner: long_field_teaser.srt shifted, clipped and spaced as its prompt asks."""

from srt import check_repair, expected

NAME = 'long_field_teaser.srt'
# What the prompt says: the shift in milliseconds, the video's length and the minimum gap between cues.
EXPECTED = expected("001", NAME, offset_ms=-1500, duration_ms=21000, gap_ms=100)


def check(run):
    return check_repair(run, "001", NAME, EXPECTED)
