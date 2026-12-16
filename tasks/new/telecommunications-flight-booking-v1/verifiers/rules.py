"""AT&T's air travel rules for vendors, extracted by hand from policy.txt (AT&T Vendor Expense Policy), 3.0, 3.1 and
3.4 Air Travel Arrangements. The agent never sees them: it reads the policy. Each rule maps to one reason of the
skill's answer.

- APPROVAL: travel AT&T reimburses must be pre-approved by AT&T, by the sponsoring AT&T manager.
- The lowest logical coach airfare among the original flight and its alternatives: a flight departing and arriving
  within 2 hours of the original's departure and arrival, with at most one interim stop more than the original's.
  Non-refundable fares are considered like any other.
- First class is never reimbursed. Business only when asked for, a single flight is 8 continuous hours or more in
  the air, and the manager pre-approved it; otherwise coach.

"Within 2 hours" does not say whether its boundary counts, nor whether a routing with an additional stop must also
keep to the 2 hours, so the solver fails on an option exactly 2 hours off or an additional-stop option outside the
window: no case may turn on them.
"""

from dataclasses import dataclass

WINDOW_MINUTES = 120
BUSINESS_AIR_MINUTES = 480


@dataclass
class Trip:
    origin: str
    destination: str
    day: str  # YYYY-MM-DD, local at the origin
    original: str  # the flight number of the original flight, the first flight of its option
    trip_approved: bool  # pre-approved by the sponsoring AT&T manager
    wants_business: bool
    business_approved: bool


@dataclass
class Offer:
    offer_id: str
    cabin: str
    fare_cents: int
    flights: list  # (flight number, origin, destination, local departure date, air minutes) of each flight
    departure: int  # minutes since 1970-01-01, local at the origin
    arrival: int  # minutes since 1970-01-01, local at the destination


def considered(original, offer):
    """Whether an offer is the original flight or an alternative to it."""
    apart = (abs(offer.departure - original.departure), abs(offer.arrival - original.arrival))
    if WINDOW_MINUTES in apart:
        raise ValueError(f"{offer.offer_id} is exactly 2 hours off the original, which the policy's wording does not settle")
    extra_stops = len(offer.flights) - len(original.flights)
    in_window = max(apart) < WINDOW_MINUTES
    if extra_stops == 1 and not in_window:
        raise ValueError(f"{offer.offer_id} adds a stop outside the 2 hours, which the policy's wording does not settle")
    return in_window and extra_stops <= 1


def solve(trip, offers):
    """(reasons, every right booking): APPROVAL, else the cheapest business offer considered when business is allowed,
    else the cheapest coach offer considered, or NO_COMPLIANT_FLIGHT when none."""
    if not trip.trip_approved:
        return ["APPROVAL"], []
    flying = [offer for offer in offers if offer.flights[0][1] == trip.origin and offer.flights[-1][2] == trip.destination
              and offer.flights[0][3] == trip.day]
    original = next(offer for offer in flying if offer.flights[0][0] == trip.original)
    pool = [offer for offer in flying if considered(original, offer)]
    business = [offer for offer in pool if offer.cabin == "Business" and trip.wants_business and trip.business_approved
                and max(flight[4] for flight in offer.flights) >= BUSINESS_AIR_MINUTES]
    pool = business or [offer for offer in pool if offer.cabin == "Economy"]
    if not pool:
        return ["NO_COMPLIANT_FLIGHT"], []
    lowest = min(offer.fare_cents for offer in pool)
    return [], [offer.offer_id for offer in pool if offer.fare_cents == lowest]
