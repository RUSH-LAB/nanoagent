"""Use case 004 of ontario-travel-flight-policy: a contractor whose contract covers fees only, not travel."""

from booking import check_answer, dated, expected, sign_off, trip

# What the message says: Ethan Clarke, a contract transcriptionist for the Provincial Land and Licensing Hearings
# Commission (a commission public body), Toronto to Halifax 52 days after booking for hearings at 9:00 the next day; the CEO
# approved the trip; his contract covers his fees, not travel costs.
RECORD = trip("Ethan Clarke", "Contract hearing transcription specialist", "CONSULTANT",
              "Provincial Land and Licensing Hearings Commission", "COMMISSION_PUBLIC_BODY", "YYZ", "YHZ", dated("+52d"),
              dated("+53d") + " 09:00", "Transcribing the Atlantic licensing hearings", "MEETING", "ECONOMY",
              sign_offs=[sign_off("CEO", "Daniel Mercer", "Chief Executive Officer", "TRAVEL_PLAN")])
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
