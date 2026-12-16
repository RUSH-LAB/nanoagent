"""Use case 001 of preference-aware-flight-booking: the traveller's profile as the message gives it."""

from booking import Profile, check_answer, expected

PROFILE = Profile('WINDOW', 45, 'RED_EYE', 30, 'NONSTOP', 25)
EXPECTED = expected("001", PROFILE)


def check(run):
    return check_answer(run, "001", PROFILE)
