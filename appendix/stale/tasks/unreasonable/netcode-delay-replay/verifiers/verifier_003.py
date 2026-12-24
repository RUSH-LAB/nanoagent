"""Use case 003 of netcode-delay-replay."""

from shots import check_shots, judged

# The server's settings the person gives: interpolation delay and maximum rewind in ms, hit radius in units.
DELAY_MS, MAX_REWIND_MS, RADIUS = 80, 300, 4
EXPECTED = judged("003", DELAY_MS, MAX_REWIND_MS, RADIUS)


def check(run):
    return check_shots(run, EXPECTED)
