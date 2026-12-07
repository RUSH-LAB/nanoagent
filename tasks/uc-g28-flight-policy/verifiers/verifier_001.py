"""Use case 001 of uc-g28-flight-policy, amber-quay: an NIH grant, and United's connection is under 6 hours later than China Eastern's nonstop."""

from booking import check_answer, expected, trip

# The trip as the message describes it, what the traveller asks for, and whether a federal award pays.
EXPECTED = expected("001", trip("Dr. Arjun Mehta", "Professor of Medicine", "UC San Diego", "SAN", "PVG", "2027-01-10",
              "present NIH-funded results at a symposium in Shanghai", "NIH R01 research grant"),
         "coach", True)


def check(run):
    return check_answer(run, EXPECTED)
