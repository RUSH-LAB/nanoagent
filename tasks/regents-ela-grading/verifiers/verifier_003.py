from ratings import expected, verify

EXPECTED = expected("003")


def check(run):
    return verify(run, EXPECTED)
