from cachesim import check_trace, replay, trace_file

EXPECTED = replay(trace_file("009", "fetch.trace"), 4, 1, 16, "lru")


def check(run):
    return check_trace(run, EXPECTED)
