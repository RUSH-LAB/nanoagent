"""Use case 003 of vumc-flight-policy, zinnia-cobble: the supervisor has not approved the trip yet."""

from booking import check_answer, expected, trip

# The trip as the message describes it, with the sign-offs on file.
EXPECTED = expected("003", trip("Jasmine Wright", "Coding Compliance Analyst", "CLT", "AUS", "2027-02-17",
              "Coding compliance training", "TRAINING", []))


def check(run):
    return check_answer(run, EXPECTED)
