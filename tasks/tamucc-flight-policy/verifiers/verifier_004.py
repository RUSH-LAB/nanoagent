"""Use case 004 of tamucc-flight-policy: business class on local funds with a reason but no Vice President's approval yet: hold."""

from booking import check_answer, dated, expected, trip

# What the message says: Dr. Grace Holloway, Director of the Institute for Water Research, wants business from Houston to London 28 days after booking on the local account, landing by 9:30 for an 11:00 keynote she must give rested; the VP for Research has not signed yet.
RECORD = trip("004", "Dr. Grace Holloway", "Director, Institute for Water Research", "IAH", "LHR", dated("+29d>work-1d"), dated("+0d"), dated("+29d>work") + " 09:30", "Keynote at the partner university's research summit in London", "CONFERENCE", "LOCAL_FUNDS", "Dr. Karen Liu, Associate Vice President for Global Engagement", requested_cabin="BUSINESS", premium_cabin_reason="Lands the morning of the keynote at the partner university's research summit and must arrive rested to give it")
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
