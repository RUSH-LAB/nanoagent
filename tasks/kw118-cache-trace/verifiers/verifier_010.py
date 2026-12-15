from cachesim import check_trace, replay

EXPECTED = replay([8, 16, 24, 32, 40, 16, 8, 32, 24, 16, 48, 32, 56, 8], 1, 5, 8, "lru")


def check(run):
    return check_trace(run, EXPECTED)
