from ratings import expected, verify

EXPECTED = expected("001")


def check(run):
    return verify(run, EXPECTED)
