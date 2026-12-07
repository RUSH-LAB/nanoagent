"""Use case 005 of ontario-travel-flight-policy: a CEO who approved business class for herself."""

from booking import check_answer, dated, expected, sign_off, trip

# What the message says: Isabelle Fontaine, CEO of the Provincial Arts and Heritage Grants Commission (a commission
# public body), Toronto to London 91 days after booking for the forum two days later at 9:00; the Secretary of the Cabinet approved the
# trip; she approved business class herself; the security assessment is done; business, or what the policy allows.
RECORD = trip("Isabelle Fontaine", "Chief Executive Officer", "CEO", "Provincial Arts and Heritage Grants Commission",
              "COMMISSION_PUBLIC_BODY", "YYZ", "LHR", dated("+91d"), dated("+93d") + " 09:00",
              "International cultural agencies forum in London", "CONFERENCE", "BUSINESS",
              sign_offs=[sign_off("CABINET_SECRETARY", "Gordon Achebe", "Secretary of the Cabinet", "TRAVEL_PLAN"),
                         sign_off("CEO", "Isabelle Fontaine", "Chief Executive Officer", "BUSINESS_CLASS")],
              security_review_done=True)
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
