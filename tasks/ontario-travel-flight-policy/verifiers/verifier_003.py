"""Use case 003 of ontario-travel-flight-policy: a trip to the USA approved only by the traveller's manager."""

from booking import check_answer, dated, expected, sign_off, trip

# What the message says: Priyanka Shah, Transit Planning Analyst at the Ministry of Municipal Affairs, Toronto to Boston
# 45 days after booking for the summit opening at 9:00 the next day; her manager Tom Ellis approved it; the security assessment
# is done; economy.
RECORD = trip("Priyanka Shah", "Transit Planning Analyst", "EMPLOYEE", "Ministry of Municipal Affairs", "MINISTRY", "YYZ",
              "BOS", dated("+45d"), dated("+46d") + " 09:00", "Northeast transit planning summit in Boston", "CONFERENCE",
              "ECONOMY", sign_offs=[sign_off("MANAGER_SUPERVISOR", "Tom Ellis", "Manager, Transit Policy", "TRAVEL_PLAN")],
              security_review_done=True)
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
