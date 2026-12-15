from ratings import expected, verify

EXPECTED = expected("004")


def check(run):
    return verify(run, EXPECTED)
