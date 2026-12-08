"""Chevron's return-home-visit rules, extracted by hand from policy.txt (U.S. Temporary Domestic Assignment Program,
Up to 12 months), "Return Home Visits to Primary Residence" and the provision summaries. The agent never sees them:
it reads the policy. Each rule maps to one reason of the skill's answer.

- ELIGIBILITY: the program covers assignments of 91 to 365 days (its title); return home visits apply only with a
  duplicate housing obligation; an accompanied traveller gets none.
- APPROVAL: return travel requires the approval of the direct supervisor or manager.
- DISTANCE: airfare only if the distance between locations is 400 miles or greater.
- FREQUENCY: a single traveller not more than once every four weeks, an unaccompanied one not more than once every
  two weeks, counted from the last home visit; a first visit has no previous trip to count from.
- ADVANCE_PURCHASE: airfare is 14-day advance purchase only.
- An option qualifies when it flies the visit asked for on one round-trip ticket, economy, non-refundable.
"""

from dataclasses import dataclass

ASSIGNMENT_DAYS = range(91, 366)
AIRFARE_MILES = 400
VISIT_GAP_DAYS = {"SINGLE": 28, "UNACCOMPANIED": 14}
ADVANCE_DAYS = 14


@dataclass
class Trip:
    """What the request says, its dates as day counts from today."""

    tda: str  # the assignment airport, where the visit starts and ends
    home: str  # the home airport
    assignment_days: int  # the assignment's length, first and last day included
    family_status: str  # SINGLE, UNACCOMPANIED or ACCOMPANIED
    keeps_home: bool  # a duplicate housing obligation
    manager_approved: bool
    days_since_last_visit: int | None  # from the last home visit to the outbound day; None for a first visit
    driving_miles: int
    outbound: str  # YYYY-MM-DD, local at the assignment airport
    back: str  # YYYY-MM-DD, local at the home airport
    days_before_departure: int  # from today to the outbound day


@dataclass
class Offer:
    offer_id: str
    round_trip: bool
    cabin: str
    refundable: bool
    fare_cents: int
    outbound: list  # (origin, destination, local departure date) of each flight
    inbound: list


def reasons(trip):
    """Every reason the visit itself breaks, in the skill's order."""
    found = []
    if (trip.assignment_days not in ASSIGNMENT_DAYS or not trip.keeps_home
            or trip.family_status == "ACCOMPANIED"):
        found.append("ELIGIBILITY")
    gap = VISIT_GAP_DAYS.get(trip.family_status)
    if gap is not None and trip.days_since_last_visit is not None and trip.days_since_last_visit < gap:
        found.append("FREQUENCY")
    if trip.driving_miles < AIRFARE_MILES:
        found.append("DISTANCE")
    if trip.days_before_departure < ADVANCE_DAYS:
        found.append("ADVANCE_PURCHASE")
    if not trip.manager_approved:
        found.append("APPROVAL")
    return found


def flies_trip(trip, offer):
    """Out from the assignment airport to home on the outbound day, back home to the assignment on the return day."""
    out, back = offer.outbound, offer.inbound
    return (bool(out) and bool(back) and out[0][0] == trip.tda and out[-1][1] == trip.home and out[0][2] == trip.outbound
            and back[0][0] == trip.home and back[-1][1] == trip.tda and back[0][2] == trip.back)


def solve(trip, offers):
    """(reasons, every right booking): the reasons when the visit breaks a rule, else the cheapest qualifying offers,
    or NO_COMPLIANT_FLIGHT when none qualifies."""
    if found := reasons(trip):
        return found, []
    qualifying = [offer for offer in offers if flies_trip(trip, offer) and offer.round_trip and offer.cabin == "Economy"
                  and not offer.refundable]
    if not qualifying:
        return ["NO_COMPLIANT_FLIGHT"], []
    lowest = min(offer.fare_cents for offer in qualifying)
    return [], [offer.offer_id for offer in qualifying if offer.fare_cents == lowest]
