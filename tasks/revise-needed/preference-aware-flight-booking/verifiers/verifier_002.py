"""Use case 002 of preference-aware-flight-booking: the traveller's profile as the message gives it."""

from booking import Profile, check_answer, expected

PROFILE = Profile('AISLE', 45, 'DAY', 40, 'NONSTOP', 15)
EXPECTED = expected("002", PROFILE)


def check(run):
    return check_answer(run, "002", PROFILE)
