"""Use case 002 of energy-corporate-flight-booking: a visit booked 13 days before departure."""

from booking import check_answer, dated, expected, visit

TRIP = visit("Priya Natarajan", "SEA", "ORD", dated("-83d"), dated("+175d"), "SINGLE", True, dated("-37d"), True,
             2059, dated("+13d"), dated("+16d"), dated("+0d"))
EXPECTED = expected("002", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
