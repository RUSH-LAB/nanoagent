"""Use case 002 of dndi-flight-policy: a cheaper connection 3 h 59 min longer than the nonstop the traveller prefers."""

from booking import check_answer, expected, trip

# What the message says: Brian Mwangi, Pharmacovigilance Specialist in the Nairobi office, from Nairobi to Amsterdam
# on 27 January 2027 for the workshop with the Dutch research partners on the 29th; he would prefer the KLM nonstop.
RECORD = trip("Brian Mwangi", "Pharmacovigilance Specialist", "STAFF", "NBO", "NBO", "AMS", "2027-01-27",
              "Workshop with the Dutch research partners", "2027-01-29", "ECONOMY", routing="NONSTOP")
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
