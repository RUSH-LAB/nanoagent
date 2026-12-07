"""Use case 001 of enisa-flight-policy: the student's scenario cobalt-ridge."""

from booking import check_decision, decide

# What the traveller's request, quoted in the prompt, says.
FACTS = {'requested_cabin': 'ECONOMY', 'wants_changeable_fare': False, 'prefers_nonstop': False}
EXPECTED, ACCEPTED = decide("001", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
