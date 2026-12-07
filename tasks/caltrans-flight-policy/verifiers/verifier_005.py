"""Use case 005 of caltrans-flight-policy: a teleworker flying to the headquarters office."""

from booking import check_answer, dated, expected, trip

# What the message says: Nadia Haddad teleworks from San Diego; her office is District 4 in Oakland; she flies San
# Diego to San Francisco 17 days after the booking day for her in-office days there.
RECORD = trip("005", "Nadia Haddad", "Traffic Safety Engineer", "Caltrans District 4 office, Oakland, CA",
              "San Diego, CA", "SAN", "SFO", "California", dated('+17d'), dated('+0d'),
              "In-office days at the District 4 office, Oakland (the traveller's headquarters)",
              "HEADQUARTERS_OFFICE_DAY", on_telework=True)
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
