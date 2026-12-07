"""Use case 002 of vumc-flight-policy, maple-tor: a Department of Defense award, and the traveller asks for Lufthansa under Open Skies."""

from booking import check_answer, dated, expected, signed, trip

# The trip as the message describes it, with the sign-offs on file.
EXPECTED = expected("002", trip("Brian Kowalski", "Associate Professor of Orthopaedic Surgery", "ORD", "MUC", dated("+190d"),
              "Present trauma research at a military medicine symposium", "CONFERENCE", [
                  signed("SUPERVISOR", "Diane Mercer", "Chair, Orthopaedic Surgery", "TRIP", "Approved the trip."),
                  signed("EXPORT_COMPLIANCE", "VUMC Export Compliance", "Export Compliance Office",
                         "INTERNATIONAL_QUESTIONNAIRE", "Approved the International Travel Questionnaire.")],
              funding="FEDERAL_AWARD",
              sponsor="U.S. Department of Defense (Congressionally Directed Medical Research Programs award)",
              preferred_airline="Lufthansa"))


def check(run):
    return check_answer(run, EXPECTED)
