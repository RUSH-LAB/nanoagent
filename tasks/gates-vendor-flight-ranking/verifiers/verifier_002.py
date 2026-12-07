"""Use case 002 of gates-vendor-flight-ranking: a 4:59am departure counts as after 9pm."""

from booking import check_answer, expected

# What the message says: Noor Haddad, New York JFK to Los Angeles on 11 February, ideally the 4:45am flight.
EXPECTED = expected("002", "JFK", "LAX", "2027-02-11", "2027-02-11T04:45")


def check(run):
    return check_answer(run, EXPECTED)
