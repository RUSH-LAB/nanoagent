from sessions import check_sessions, expected

EXPECTED = expected("007", 25)


def check(run):
    return check_sessions(run, EXPECTED)
