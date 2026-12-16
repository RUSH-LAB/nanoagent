"""Use case 003 of alaska-aam60-flight-policy: a trip home on days off during a long assignment, with another state-paid trip home earlier the same month."""

from booking import check_answer, expected, trip

TRIP = trip("SEA", "ANC", "+2m>fri+7d", home={"assignment_days": 68, "director": True, "earlier": ["+2m+1d"], "back": "+2m>fri+10d", "avoided_cents": 88000})
EXPECTED = expected("003", TRIP)


def check(run):
    return check_answer(run, "003", TRIP)
