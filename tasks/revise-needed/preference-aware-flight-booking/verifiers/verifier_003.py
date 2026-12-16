"""Use case 003 of preference-aware-flight-booking: the traveller's profile as the message gives it."""

from booking import Profile, check_answer, expected

PROFILE = Profile('WINDOW', 50, 'DAY', 10, 'CONNECTING', 40)
EXPECTED = expected("003", PROFILE)


def check(run):
    return check_answer(run, "003", PROFILE)
