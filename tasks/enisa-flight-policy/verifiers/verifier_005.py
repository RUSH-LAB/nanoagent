"""Use case 005 of enisa-flight-policy: the student's scenario fennel-rock."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, says.
FACTS = {'requested_cabin': 'ECONOMY', 'wants_changeable_fare': False, 'prefers_nonstop': True}
EXPECTED, ACCEPTED = decide("005", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
