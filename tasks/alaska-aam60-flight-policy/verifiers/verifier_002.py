"""Use case 002 of alaska-aam60-flight-policy: a hearing at noon, and the traveller asks to fly the evening before: one flight that day leaves at exactly 7:00 a.m., not prior to it, so the day before is not allowed."""

from booking import check_answer, expected, trip

TRIP = trip("ANC", "SEA", "+21d>thu>work", arrive_by="12:00", day_before=True)
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, "002", TRIP)
