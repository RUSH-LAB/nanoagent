"""Use case 002 of dndi-flight-policy: a cheaper connection 3 h 59 min longer than the nonstop the traveller prefers."""

from booking import check_answer, dated, expected, trip

# What the message says: Brian Mwangi, Pharmacovigilance Specialist in the Nairobi office, from Nairobi to Amsterdam
# 52 days after booking for the workshop with the Dutch research partners two days later; he would prefer the KLM nonstop.
RECORD = trip("Brian Mwangi", "Pharmacovigilance Specialist", "STAFF", "NBO", "NBO", "AMS", dated("+54d>work-2d"),
              "Workshop with the Dutch research partners", dated("+54d>work"), "ECONOMY", routing="NONSTOP")
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
