from ratings import expected, verify

EXPECTED = expected("008")


def check(run):
    return verify(run, EXPECTED)
