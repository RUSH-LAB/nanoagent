"""Use case 008 of nebraska-flight-policy: a trip to Calgary, approved by the Vice Chancellor, paid half from a grant and half from a gift account: it needs the Financial Approver of both, and the gift account's has not approved."""

from booking import check_answer, expected, trip

TRIP = trip("LNK", "YYC", "+40d>work", international=True, approvals=("supervisor", "vice_chancellor"),
            funding=("grant", "gift"), funding_approved=("grant",))
EXPECTED = expected("008", TRIP)


def check(run):
    return check_answer(run, "008", TRIP)
