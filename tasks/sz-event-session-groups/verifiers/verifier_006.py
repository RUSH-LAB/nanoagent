from sessions import check_sessions, expected

EXPECTED = expected("006", 12)


def check(run):
    return check_sessions(run, EXPECTED)
