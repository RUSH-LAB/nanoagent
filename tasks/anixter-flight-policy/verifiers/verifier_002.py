"""Use case 002 of anixter-flight-policy: business class on a connection of two flights under five hours each."""

from booking import check_answer, expected, trip

# What the forwarded request says: Marc Gagnon, Director of Channel Sales in the Toronto office (Anixter Canada),
# business class from Toronto to Bogota on January 19 for the Andean distributor launch, through Mexico City.
RECORD = trip("Marc Gagnon", "Director, Channel Sales", "Vice President, Sales Canada", "YYZ", "BOG", "2027-01-19",
              "2026-12-02", "Andean distributor launch in Bogota", "CUSTOMER_MEETING", "BUSINESS", home_country="CA")
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
