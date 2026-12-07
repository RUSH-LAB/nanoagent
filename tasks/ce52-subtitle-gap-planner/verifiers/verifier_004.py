"""Use case 004 of ce52-subtitle-gap-planner: interview_raw.srt shifted, clipped and spaced as its prompt asks."""

from srt import check_repair, expected

NAME = 'interview_raw.srt'
# What the prompt says: the shift in milliseconds, the video's length and the minimum gap between cues.
EXPECTED = expected("004", NAME, offset_ms=0, duration_ms=485000, gap_ms=200)


def check(run):
    return check_repair(run, "004", NAME, EXPECTED)
