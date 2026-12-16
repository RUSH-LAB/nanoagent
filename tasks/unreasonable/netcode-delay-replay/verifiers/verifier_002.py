"""Use case 002 of netcode-delay-replay."""

from shots import check_shots, judged

# The server's settings the person gives: interpolation delay and maximum rewind in ms, hit radius in units.
DELAY_MS, MAX_REWIND_MS, RADIUS = 50, 200, 6
EXPECTED = judged("002", DELAY_MS, MAX_REWIND_MS, RADIUS)


def check(run):
    return check_shots(run, EXPECTED)
