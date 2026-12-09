"""Use case 006 of alaska-aam60-flight-policy: a flight home after a meeting that ends at 2 p.m.: two flights that evening land before 10:00 p.m., so the extra night and the traveller's cheap 7 a.m. flight next morning are not allowed, and the cheaper evening flight is booked."""

from booking import check_answer, expected, trip

TRIP = trip("SEA", "ANC", "+24d>tue>work", business_ends="14:00", next_morning=True)
EXPECTED = expected("006", TRIP)


def check(run):
    return check_answer(run, "006", TRIP)
