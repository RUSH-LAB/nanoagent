"""Use case 003 of tamucc-flight-policy: a federal grant abroad: Fly America over the cheaper foreign airline."""

from booking import check_answer, expected, trip

# What the message says: Dr. Isabel Fuentes, Associate Professor of Fisheries Science, flies Houston to Mexico City on February 22 for a talk the next morning, on her federal research grant, cheapest economy the rules allow; her chair approved the travel request.
RECORD = trip("003", "Dr. Isabel Fuentes", "Associate Professor of Fisheries Science", "IAH", "MEX", "2027-02-22", "2027-01-18", "2027-02-23 08:00", "Present research at the Gulf fisheries congress in Mexico City", "RESEARCH", "FEDERAL_SPONSORED_RESEARCH", "Dr. Amy Chen, Chair of Life Sciences")
EXPECTED = expected("003", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
