from ratings import expected, verify

EXPECTED = expected("009")


def check(run):
    return verify(run, EXPECTED)
