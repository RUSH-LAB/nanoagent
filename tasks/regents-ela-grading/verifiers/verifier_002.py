from ratings import expected, verify

EXPECTED = expected("002")


def check(run):
    return verify(run, EXPECTED)
