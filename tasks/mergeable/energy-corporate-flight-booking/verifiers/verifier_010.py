"""Use case 010 of energy-corporate-flight-booking: a traveller who gave up her home, so has no duplicate housing obligation, and gets no home visits."""

from booking import check_answer, expected, visit

TRIP = visit("MSY", "MCI", "-90d", "+90d", "SINGLE", False, "-40d", True, 810, "+17d", "+20d")
EXPECTED = expected("010", TRIP)


def check(run):
    return check_answer(run, "010", TRIP)
