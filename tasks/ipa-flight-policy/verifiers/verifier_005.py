"""Use case 005 of ipa-flight-policy: a refundable ticket wanted to Atlanta."""

from booking import check_answer, dated, expected, trip

# What the message says: Keisha Monroe, Global Team operations associate based in New York, to a training in
# Atlanta starting 15:00 9 days after the booking day, flying that morning; wants a refundable ticket in case the date
# changes; her Assignment Supervisor, Tom Brennan, approved it.
RECORD = trip("Keisha Monroe", "Operations Associate", "GLOBAL_TEAM", "JFK", "ATL", dated('+9d>work'), dated('+9d>work') + " 15:00",
              "Finance systems training in Atlanta", "TRAINING", [("ASSIGNMENT_SUPERVISOR", "Tom Brennan", "TRIP")],
              wants_refundable=True)
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
