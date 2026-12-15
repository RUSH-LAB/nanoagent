from ratings import expected, verify

EXPECTED = expected("010")


def check(run):
    return verify(run, EXPECTED)
