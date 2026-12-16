from sessions import check_sessions, expected

EXPECTED = expected("010", 8)


def check(run):
    return check_sessions(run, EXPECTED)
