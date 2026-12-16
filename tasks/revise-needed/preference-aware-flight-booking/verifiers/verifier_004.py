"""Use case 004 of preference-aware-flight-booking: the traveller's profile as the message gives it."""

from booking import Profile, check_answer, expected

PROFILE = Profile('AISLE', 30, 'RED_EYE', 35, 'NONSTOP', 35)
EXPECTED = expected("004", PROFILE)


def check(run):
    return check_answer(run, "004", PROFILE)
