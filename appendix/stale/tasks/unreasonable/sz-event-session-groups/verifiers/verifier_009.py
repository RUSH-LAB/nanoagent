from sessions import check_sessions, expected

EXPECTED = expected("009", 40)


def check(run):
    return check_sessions(run, EXPECTED)
