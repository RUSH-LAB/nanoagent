"""Use case 004 of enisa-flight-policy: the student's scenario willow-crest."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, says.
FACTS = {'requested_cabin': 'ECONOMY', 'wants_changeable_fare': True, 'prefers_nonstop': False}
EXPECTED, ACCEPTED = decide("004", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
