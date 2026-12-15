from ratings import expected, verify

EXPECTED = expected("005")


def check(run):
    return verify(run, EXPECTED)
