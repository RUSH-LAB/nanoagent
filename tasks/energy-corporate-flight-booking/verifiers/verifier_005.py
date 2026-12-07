"""Use case 005 of energy-corporate-flight-booking: a search whose only option is two one-way tickets."""

from booking import check_answer, dated, expected, visit

TRIP = visit("Luis Ferreira", "LAS", "MCO", dated("-34d"), dated("+145d"), "UNACCOMPANIED", True, dated("-5d"), True,
             2443, dated("+44d"), dated("+46d"), dated("+0d"))
EXPECTED = expected("005", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
