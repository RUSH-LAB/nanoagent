"""Use case 003 of tamucc-flight-policy: a federal grant abroad: Fly America over the cheaper foreign airline."""

from booking import check_answer, dated, expected, trip

# What the message says: Dr. Isabel Fuentes, Associate Professor of Fisheries Science, flies Houston to Mexico City 35 days after booking for a talk the next morning, on her federal research grant, cheapest economy the rules allow; her chair approved the travel request.
RECORD = trip("003", "Dr. Isabel Fuentes", "Associate Professor of Fisheries Science", "IAH", "MEX", dated("+36d>work-1d"), dated("+0d"), dated("+36d>work") + " 08:00", "Present research at the Gulf fisheries congress in Mexico City", "RESEARCH", "FEDERAL_SPONSORED_RESEARCH", "Dr. Amy Chen, Chair of Life Sciences")
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
