"""Use case 001 of vumc-flight-policy, gorse-inlet: business approved only if the trip qualifies, on a 4-hour nonstop and a connection of 4h 35m."""

from booking import check_answer, dated, expected, signed, trip

# The trip as the message describes it, with the sign-offs on file.
EXPECTED = expected("001", trip("Jorge Castillo", "Director of Clinic Operations", "DFW", "SFO", dated("+73d"),
              "Site visit at a partner clinic", "SITE_VISIT", [
                  signed("SUPERVISOR", "Elena Ruiz", "Vice President, Ambulatory Operations", "TRIP", "Approved the trip."),
                  signed("OFFICER", "Dr. Elena Ruiz", "Vice President, Ambulatory Operations", "PREMIUM_CABIN",
                         "Business class if the trip meets one of the policy's conditions for it.",
                         subject_to_policy=True)],
              requested_cabin="BUSINESS"))


def check(run):
    return check_answer(run, EXPECTED)
