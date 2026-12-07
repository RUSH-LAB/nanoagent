"""Use case 004 of energy-corporate-flight-booking: a 91-day assignment whose last day is before the return flight."""

from booking import check_answer, dated, expected, visit

TRIP = visit("Sam Okafor", "PHX", "BOS", dated("-67d"), dated("+23d"), "UNACCOMPANIED", True, dated("-6d"), True,
             2754, dated("+21d"), dated("+24d"), dated("+0d"))
EXPECTED = expected("004", TRIP)


def check(run):
    return check_answer(run, EXPECTED)
