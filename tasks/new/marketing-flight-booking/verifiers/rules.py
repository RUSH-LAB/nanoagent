"""Interpublic Group's air travel rules, extracted by hand from policy.txt (SP&P 113, Travel and Entertainment, US and
Canada), section 7. The agent never sees them: it reads the policy. Each rule maps to one reason of the skill's
answer.

- GROUP_TRAVEL (7.9): no more than 20 employees together, no more than half of a division, and no more than half of
  a manager's direct reports.
- DESTINATION (7.11): no travel to a destination rated 5 (very high), unless the Vice President, Crisis Management &
  Business Continuity approved it.
- 7.4: the lowest fare within a 2-hour window of the requested departure time, on any carrier.
- 7.1, 7.3, 7.7, 7.13: no web fares, no non-commercial aircraft (charter), no upgraded fares, no helicopters.
- 7.5: coach; business when asked for and the trip qualifies (inter-continental, or Alaska or Hawaii, on flights of
  more than 6 hours) or has a pre-trip class of service exception. On a 2-class plane the front cabin may be flown
  for a trip that qualifies for business.

"Within a 2-hour window" does not say whether its boundary counts, and "flights that are more than 6 hours" not
whether a connection's flights add up, so the solver fails on an option leaving exactly 2 hours off or a business
option where the two readings disagree: no case may turn on them.
"""

from dataclasses import dataclass

GROUP_MOST = 20
WINDOW_MINUTES = 120
BUSINESS_MINUTES = 360
EXCLUDED_FARES = {"Web fare", "Upgraded fare"}


@dataclass
class Trip:
    origin: str
    destination: str
    departure: int  # the requested departure, minutes since 1970-01-01 local at the origin
    day: str
    long_haul_region: bool  # inter-continental, or to Alaska or Hawaii
    wants_business: bool
    class_exception: bool  # a pre-trip class of service exception approved
    travellers: int  # IPG employees on the same flight
    division: tuple  # (travelling, in the division) of the largest division among them
    reports: tuple  # (travelling, direct reports) of a manager among them, or (0, 0)
    destination_rating: int  # IPG's risk rating, 1 to 5
    destination_approved: bool  # the VP, Crisis Management & Business Continuity approved it


@dataclass
class Offer:
    offer_id: str
    service: str
    cabin: str
    aircraft_cabins: int
    fare_type: str
    fare_cents: int
    flights: list  # (origin, destination, local departure date, air minutes) of each flight
    departure: int


def reasons(trip):
    found = []
    travelling, members = trip.division
    reports, total = trip.reports
    if trip.travellers > GROUP_MOST or 2 * travelling > members or 2 * reports > total:
        found.append("GROUP_TRAVEL")
    if trip.destination_rating == 5 and not trip.destination_approved:
        found.append("DESTINATION")
    return found


def qualifies(trip, offer):
    """Whether the trip qualifies for business on this offer, read both ways for a connection."""
    if not trip.long_haul_region:
        return False
    total = sum(flight[3] for flight in offer.flights) > BUSINESS_MINUTES
    longest = max(flight[3] for flight in offer.flights) > BUSINESS_MINUTES
    if total != longest:
        raise ValueError(f"{offer.offer_id}: business depends on whether a connection's flights add up")
    return total


def front_cabin(trip, offer):
    """A business seat the policy allows: business, or the front cabin of a 2-class plane, when the trip qualifies or
    has an exception."""
    if offer.cabin == "Business" or (offer.cabin == "First" and offer.aircraft_cabins == 2):
        return trip.class_exception or qualifies(trip, offer)
    return False


def solve(trip, offers):
    """(reasons, every right booking): the request's reasons, else the cheapest business seat when wanted and
    allowed, else the cheapest coach seat, among commercial flights in the window, or NO_COMPLIANT_FLIGHT."""
    if found := reasons(trip):
        return found, []
    flying = []
    for offer in offers:
        if offer.flights[0][0] != trip.origin or offer.flights[-1][1] != trip.destination or offer.flights[0][2] != trip.day:
            continue
        if abs(offer.departure - trip.departure) == WINDOW_MINUTES:
            raise ValueError(f"{offer.offer_id} leaves exactly 2 hours off, which the policy's wording does not settle")
        if (abs(offer.departure - trip.departure) < WINDOW_MINUTES and offer.service == "Scheduled"
                and offer.fare_type not in EXCLUDED_FARES):
            flying.append(offer)
    business = [offer for offer in flying if trip.wants_business and front_cabin(trip, offer)]
    pool = business or [offer for offer in flying if offer.cabin == "Economy"]
    if not pool:
        return ["NO_COMPLIANT_FLIGHT"], []
    lowest = min(offer.fare_cents for offer in pool)
    return [], [offer.offer_id for offer in pool if offer.fare_cents == lowest]
