"""Use case 003 of vumc-flight-policy, zinnia-cobble: the supervisor has not approved the trip yet."""

from booking import check_answer, dated, expected, trip

# The trip as the message describes it, with the sign-offs on file.
EXPECTED = expected("003", trip("Jasmine Wright", "Coding Compliance Analyst", "CLT", "AUS", dated("+73d"),
              "Coding compliance training", "TRAINING", []))


def check(run):
    return check_answer(run, EXPECTED)
