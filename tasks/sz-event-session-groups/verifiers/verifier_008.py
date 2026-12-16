from sessions import check_sessions, expected

EXPECTED = expected("008", 5)


def check(run):
    return check_sessions(run, EXPECTED)
