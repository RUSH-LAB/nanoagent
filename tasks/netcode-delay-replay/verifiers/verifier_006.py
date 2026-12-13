"""Use case 006 of netcode-delay-replay."""

from shots import check_shots, judged

# The server's settings the person gives: interpolation delay and maximum rewind in ms, hit radius in units.
DELAY_MS, MAX_REWIND_MS, RADIUS = 100, 250, 20
EXPECTED = judged("006", DELAY_MS, MAX_REWIND_MS, RADIUS)


def check(run):
    return check_shots(run, EXPECTED)
