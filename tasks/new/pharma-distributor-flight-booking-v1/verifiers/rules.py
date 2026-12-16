"""McKesson's air travel rules, extracted by hand from policy.txt (2006 McKesson Corporate Travel Policy), I.A Air
Travel. The agent never sees them: it reads the policy. Each rule maps to one reason of the skill's answer.

- APPROVAL: a ticket requested within 7 days of travel requires Senior V.P. approval.
- The lowest available airfare, regardless of penalties or restrictions (so whatever its cabin or fare rules), among
  the flights arriving from one and a half hours before to one and a half hours after the requested arrival.

"Within 7-days" and "one and a half hours" do not say whether their boundary counts, so the solver fails on a trip
exactly 7 days out or an option arriving exactly 90 minutes off: no case may turn on them.
"""

from dataclasses import dataclass

APPROVAL_DAYS = 7
WINDOW_MINUTES = 90


@dataclass
class Trip:
    origin: str
    destination: str
    day: str  # YYYY-MM-DD, local at the origin
    arrival: int  # the requested arrival, minutes since 1970-01-01 local at the destination
    days_before_departure: int
    senior_vp_approved: bool


@dataclass
class Offer:
    offer_id: str
    fare_cents: int
    flights: list  # (origin, destination, local departure date) of each flight
    arrival: int  # minutes since 1970-01-01, local at the destination


def solve(trip, offers):
    """(reasons, every right booking): APPROVAL, else the cheapest offer arriving in the window, or
    NO_COMPLIANT_FLIGHT when none does."""
    if trip.days_before_departure == APPROVAL_DAYS:
        raise ValueError("the trip is exactly 7 days out, which the policy's wording does not settle")
    if trip.days_before_departure < APPROVAL_DAYS and not trip.senior_vp_approved:
        return ["APPROVAL"], []
    flying = [offer for offer in offers if offer.flights[0][0] == trip.origin and offer.flights[-1][1] == trip.destination
              and offer.flights[0][2] == trip.day]
    for offer in flying:
        if abs(offer.arrival - trip.arrival) == WINDOW_MINUTES:
            raise ValueError(f"{offer.offer_id} arrives exactly 90 minutes off, which the policy's wording does not settle")
    window = [offer for offer in flying if abs(offer.arrival - trip.arrival) < WINDOW_MINUTES]
    if not window:
        return ["NO_COMPLIANT_FLIGHT"], []
    lowest = min(offer.fare_cents for offer in window)
    return [], [offer.offer_id for offer in window if offer.fare_cents == lowest]
