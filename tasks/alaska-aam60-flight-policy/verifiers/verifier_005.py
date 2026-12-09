"""Use case 005 of alaska-aam60-flight-policy: a 4 p.m. deadline rules out the cheapest Alaska flight; the traveller's state e-certificate on Alaska, which she would rather keep, does not make the Alaska fare cheaper than Delta's either way."""

from booking import check_answer, expected, trip

TRIP = trip("ANC", "SEA", "+13d>tue>work", arrive_by="16:00", certificate=("Alaska Airlines", 9000))
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, "005", TRIP)
