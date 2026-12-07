"""Use case 001 of ontario-travel-flight-policy: business class approved by an assistant deputy minister, which is not enough."""

from booking import check_answer, dated, expected, sign_off, trip

# What the message says: Amara Nwosu, Director, Trade Policy at the Ministry of Economic Development and Trade,
# Toronto to London 49 days after booking for the trade summit opening two days later at 9:00; the Secretary of the Cabinet
# approved the trip, the assistant deputy minister approved business class, the security assessment is done; business,
# or what the policy allows.
RECORD = trip("Amara Nwosu", "Director, Trade Policy", "EMPLOYEE", "Ministry of Economic Development and Trade", "MINISTRY", "YYZ", "LHR",
              dated("+49d"), dated("+51d") + " 09:00", "UK-Canada trade summit in London", "NEGOTIATION", "BUSINESS",
              sign_offs=[sign_off("CABINET_SECRETARY", "Gordon Achebe", "Secretary of the Cabinet", "TRAVEL_PLAN"),
                         sign_off("ASSISTANT_DEPUTY_MINISTER", "Sofia Marchetti",
                                  "Assistant Deputy Minister, International Trade Division", "BUSINESS_CLASS")],
              security_review_done=True)
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
