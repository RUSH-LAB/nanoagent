"""Use case 006 of pumping-quiz: three non-regularity problems over a and b, at least one proof pumping down only."""

from quiz import check_run, expected, Request

NONREGULAR = "nonregular"
REGULAR = "regular"

REQUEST = Request(("a", "b"), [10] * 3, [NONREGULAR] * 3, pump_down=True)
EXPECTED = expected(REQUEST)


def check(run):
    return check_run(run, REQUEST, "006")
