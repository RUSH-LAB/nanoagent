"""Use case 007 of alaska-aam60-flight-policy: a traveller over 300 pounds: two coach seats or one first class ticket, whichever costs less, and Delta's first class fare is less than two of its coach seats."""

from booking import check_answer, expected, trip

TRIP = trip("ANC", "SEA", "+30d>wed>work", weight=340)
EXPECTED = expected("007", TRIP)


def check(run):
    return check_answer(run, "007", TRIP)
