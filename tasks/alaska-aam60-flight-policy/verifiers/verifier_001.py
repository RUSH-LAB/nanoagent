"""Use case 001 of alaska-aam60-flight-policy: a federally funded trip to Vancouver for a 6 p.m. session: the cheaper Air Canada fare is out without an Open Skies confirmation, and the later Alaska flight lands too late."""

from booking import check_answer, expected, trip

TRIP = trip("ANC", "YVR", "+35d>wed>work", arrive_by="18:00", federal=True)
EXPECTED = expected("001", TRIP)


def check(run):
    return check_answer(run, "001", TRIP)
