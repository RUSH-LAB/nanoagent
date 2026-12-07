"""Use case 002 of uc-g28-flight-policy, pewter-moth: business costs less than economy on the same American flight."""

from booking import check_answer, expected, trip

# The trip as the message describes it, what the traveller asks for, and whether a federal award pays.
EXPECTED = expected("002", trip("Rafael Ortega", "Assistant Dean of Admissions", "UCLA", "JFK", "LAX", "2026-12-15",
              "return from a recruiting trip", "campus general funds"),
         "business", False)


def check(run):
    return check_answer(run, EXPECTED)
