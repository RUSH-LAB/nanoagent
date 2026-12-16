"""Use case 005 of preference-aware-flight-booking: the traveller's profile as the message gives it."""

from booking import Profile, check_answer, expected

PROFILE = Profile('WINDOW', 34, 'DAY', 33, 'NONSTOP', 33)
EXPECTED = expected("005", PROFILE)


def check(run):
    return check_answer(run, "005", PROFILE)
