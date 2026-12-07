"""Use case 002 of enisa-flight-policy: the student's scenario umber-glen."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, says.
FACTS = {'requested_cabin': 'BUSINESS', 'wants_changeable_fare': False, 'prefers_nonstop': False}
EXPECTED, ACCEPTED = decide("002", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
