from ratings import expected, verify

EXPECTED = expected("007")


def check(run):
    return verify(run, EXPECTED)
