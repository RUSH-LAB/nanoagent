"""Use case 004 of vumc-flight-policy, birch-ember: the officer approved business in writing, on flights over four hours."""

from booking import check_answer, dated, expected, signed, trip

# The trip as the message describes it, with the sign-offs on file.
EXPECTED = expected("004", trip("Daniel Osei", "Associate Professor of Surgery", "ATL", "CDG", dated("+64d"),
              "Invited talk at a European transplant congress", "CONFERENCE", [
                  signed("SUPERVISOR", "Miriam Hale", "Chair, Department of Surgery", "TRIP", "Approved the trip."),
                  signed("OFFICER", "Dr. Miriam Hale", "Executive Vice President for Surgical Services",
                         "PREMIUM_CABIN", "Approved business class for this trip."),
                  signed("EXPORT_COMPLIANCE", "VUMC Export Compliance", "Export Compliance Office",
                         "INTERNATIONAL_QUESTIONNAIRE", "Approved the International Travel Questionnaire.")],
              requested_cabin="BUSINESS"))


def check(run):
    return check_answer(run, EXPECTED)
