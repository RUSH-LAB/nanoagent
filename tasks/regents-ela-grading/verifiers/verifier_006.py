from ratings import expected, verify

EXPECTED = expected("006")


def check(run):
    return verify(run, EXPECTED)
