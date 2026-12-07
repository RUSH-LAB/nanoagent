"""Use case 005 of dndi-flight-policy: a train of 4 h 05 min that arrives in time."""

from booking import check_answer, expected, trip

# What the message says: Lukas Brunner, a consultant, economy from Zurich to Paris on 25 February 2027 for an
# afternoon meeting with the French partners; the fastest train takes 4 h 05 min and gets him there in time.
RECORD = trip("Lukas Brunner", "Consultant, formulation development", "CONSULTANT", "ZRH", "ZRH", "CDG",
              "2027-02-25", "Afternoon meeting with the French partners", "2027-02-25", "ECONOMY", train_minutes=245)
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
