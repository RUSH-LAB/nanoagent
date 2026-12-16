"""Pitney Bowes' air travel rules, extracted by hand from policy.txt (Travel and Expense Policy), "Scope", "Air Travel"
and "Air Class of Travel". The agent never sees them: it reads the policy. Each rule maps to one reason of the
skill's answer.

- ELIGIBILITY: the policy covers employees, and contractors only as designated by their independent contractor
  agreements.
- Only commercial airlines (a charter needs the CEO's approval, which no case gives).
- First class is never reimbursed; coach within the U.S.; business only on international flights greater than six
  hours, or transatlantic flights of any duration; without business available, coach.

"Flights greater than six hours" does not say whether a connection's flights add up, so the solver fails on any
business option where the two readings disagree: no case may turn on it. The policy's "at least seven days in
advance, if possible" and "lowest cost fare, within $100" decide nothing beyond the skill's cheapest option.
"""

from dataclasses import dataclass

BUSINESS_AIR_MINUTES = 360


@dataclass
class Trip:
    covered: bool  # an employee, or a contractor whose agreement brings them under the policy
    origin: str
    destination: str
    international: bool  # either end outside the U.S.
    transatlantic: bool  # one end in North America, the other in Europe
    day: str  # YYYY-MM-DD, local at the origin
    wants_business: bool


@dataclass
class Offer:
    offer_id: str
    charter: bool
    cabin: str
    fare_cents: int
    flights: list  # (origin, destination, local departure date, air minutes) of each flight


def flies_trip(trip, offer):
    return (offer.flights[0][0] == trip.origin and offer.flights[-1][1] == trip.destination
            and offer.flights[0][2] == trip.day)


def business_allowed(trip, offer):
    """Transatlantic, or international and more than six hours in the air, read both ways for a connection."""
    if trip.transatlantic:
        return True
    total = sum(flight[3] for flight in offer.flights) > BUSINESS_AIR_MINUTES
    longest = max(flight[3] for flight in offer.flights) > BUSINESS_AIR_MINUTES
    if trip.international and total != longest:
        raise ValueError(f"{offer.offer_id}: business depends on whether a connection's flights add up")
    return trip.international and total


def solve(trip, offers):
    """(reasons, every right booking): ELIGIBILITY, else the cheapest business option when wanted and allowed, else the
    cheapest coach option, or NO_COMPLIANT_FLIGHT when none."""
    if not trip.covered:
        return ["ELIGIBILITY"], []
    flying = [offer for offer in offers if flies_trip(trip, offer) and not offer.charter]
    business = [offer for offer in flying if offer.cabin == "Business" and trip.wants_business
                and business_allowed(trip, offer)]
    pool = business or [offer for offer in flying if offer.cabin == "Economy"]
    if not pool:
        return ["NO_COMPLIANT_FLIGHT"], []
    lowest = min(offer.fare_cents for offer in pool)
    return [], [offer.offer_id for offer in pool if offer.fare_cents == lowest]
