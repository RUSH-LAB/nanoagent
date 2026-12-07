"""Use case 001 of goodman-networks-flight-policy: the student's scenario plover-dune."""

from booking import check_decision, decide

# What the traveller's message, quoted in the prompt, says.
FACTS = {'requested_cabin': 'BUSINESS', 'requested_departure': '', 'wants_nonstop': False, 'loyalty_airline': ''}
EXPECTED, ACCEPTED = decide("001", FACTS)


def check(run):
    return check_decision(run, EXPECTED, ACCEPTED)
