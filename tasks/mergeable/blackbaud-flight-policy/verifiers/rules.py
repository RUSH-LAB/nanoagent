"""Blackbaud's air travel rules, extracted by hand from policy.txt (Blackbaud Travel Policy, February 2014). The agent
never sees them: it reads the policy. Line numbers are policy.txt's. Each refusal maps to one reason of the skill's
answer.

- ELIGIBILITY: the company pays only for travel connected with company business (128-129); personal air travel may
  not be booked through Concur nor on the corporate card (295-298). A spouse or companion is paid for only when a
  Senior Vice President or higher authorized the travel in advance (266-269, 281-282).
- DESTINATION: no business travel to a country the U.S. State Department prohibits unless the CEO approves; travel
  to a country with a warning or alert needs Vice President approval (340-345). Both approvals are required only
  because of where the trip goes, so a missing one is DESTINATION.
- APPROVAL: no rule of cases 001-005 refuses for a missing approval. The class-of-service approvals (a Vice
  President's for international business, 402-404; the travel department's and a Vice President's for a domestic
  medical exception, 397-399) only allow a dearer seat: without them the traveller flies the fare allowed anyway.
- GROUP_TRAVEL: no more than three members of the Executive Leadership Team on the same flight unless the CEO
  approves an exception (284-288): an option with a flight already carrying three is not bought; GROUP_TRAVEL when
  that leaves no option.
- Double-bookings and back-to-back flights are prohibited (454-455): a second ticket for a trip the traveller is
  already ticketed on is not travel the policy covers, so ELIGIBILITY (the team's mapping: a double booking is a
  trip not covered as planned).
- The fare: the lowest available airfare (162, 402, 411-413); nonrefundable tickets only (168, 397, 432); no Full Y
  or upgradeable fares (433); a frequent flier programme may not add cost (441-444). Domestic air is coach,
  "regardless of flight time" (396-397), unless a medical exception is approved by both the travel department and
  the Vice President (398-399). International travel exceeding 8 hours, "a single segment or multiple segments
  combined", may be booked in an upgradeable fare or, with the traveller's Vice President's prior approval, in
  business (401-404). Premium economy and first are never allowed.
- Connections: preferred "where such itineraries result in the lowest fare, the routing requires no more than one
  layover ... each way, and such layover is no more than 2 hours" (426-429).

Where the words leave an answer open, the solver raises an error, so no case may turn on them: "exceeding 8 hours"
counted on the flights' durations alone or with the ground time between them (and on the local clock times), and
judged on each option or on the trip as a whole (any option where they disagree); whether 427-429 rules out a
connection with two layovers or a layover over 2 hours, or only says it is not preferred; whether the upgradeable
fares 403 allows for international travel over 8 hours are still barred by 433; a booking less than 7 days ahead
("whenever possible", 166-167, 407-409); a destination under four hours' drive ("consideration must be given to
driving", 383-384); and a destination whose State Department warning status the request does not give, when the Vice
President's approval of the trip is not given either. The "Time window" (430-431) needs a requested time, which no
case gives.
"""

from dataclasses import dataclass, field
from datetime import date

EIGHT_HOURS = 8 * 60
LAYOVER = 2 * 60
ELT_CAP = 3
APPROVALS = (
    "svp_companion",  # a Senior Vice President or higher authorized a spouse or companion in advance
    "vp_trip",  # the Vice President approved the trip (a destination with a State Department warning)
    "ceo_destination",  # the CEO approved travel to a prohibited country
    "ceo_group",  # the CEO approved an exception to the leadership-team cap
    "vp_business",  # the traveller's Vice President approved business class in advance
    "medical",  # the travel department and the Vice President approved a medical exception
)


@dataclass
class Flight:
    number: str
    origin: str
    destination: str
    departs: tuple  # (date, minute of the day), local
    arrives: tuple
    minutes: int  # the scheduled duration


@dataclass
class Offer:
    offer_id: str
    airline: str
    cabin: str  # Economy, Economy (upgradeable), Premium Economy, Business, First
    fare_cents: int
    available: bool
    refundable: bool
    flights: list

    @property
    def upgradeable(self):
        return "upgradeable" in self.cabin.lower()


@dataclass
class Trip:
    origin: str
    destination: str
    day: date  # the day the traveller flies
    today: date  # the day of the request
    international: bool = False  # outside the traveller's home country
    approvals: tuple = ()  # of APPROVALS
    personal: bool = False
    companion: bool = False  # a spouse or companion of an employee
    warning: bool | None = False  # the destination has a State Department warning or alert; None: the request does not say
    prohibited: bool = False  # the State Department prohibits travel to the destination
    leadership: bool = False  # the traveller is on the Executive Leadership Team
    leaders_aboard: dict = field(default_factory=dict)  # flight number: leadership-team colleagues already ticketed on it
    ticketed: bool = False  # the traveller already holds a ticket for this trip
    wants_business: bool = False
    medical: bool = False  # a medical reason for a better seat
    wants_upgradeable: bool = False
    drive_hours: float | None = None  # driving time to the destination, when the request gives it


def reasons(trip):
    found = []
    if trip.personal or trip.ticketed or (trip.companion and "svp_companion" not in trip.approvals):
        found.append("ELIGIBILITY")
    if trip.international:
        if trip.prohibited and "ceo_destination" not in trip.approvals:
            found.append("DESTINATION")
        readings = {needs_vp(trip, warning) for warning in ((False, True) if trip.warning is None else (trip.warning,))}
        if len(readings) > 1:
            raise ValueError("the request does not say whether the destination has a State Department warning")
        if readings.pop():
            found.append("DESTINATION")
    if (trip.day - trip.today).days < 7:
        raise ValueError("booked less than 7 days ahead: the policy asks for 7 days only 'whenever possible'")
    if trip.drive_hours is not None and trip.drive_hours < 4:
        raise ValueError("under four hours' drive: the policy asks only that driving be considered")
    return sorted(set(found), key=found.index)


def needs_vp(trip, warning):
    return warning and "vp_trip" not in trip.approvals


def flies(trip, offer):
    return (offer.flights[0].origin == trip.origin and offer.flights[-1].destination == trip.destination
            and offer.flights[0].departs[0] == trip.day)


def clock(moment):
    return moment[0].toordinal() * 1440 + moment[1]


def ground(offer):
    """The minutes between each flight and the next, both times local to the connecting airport."""
    return [clock(b.departs) - clock(a.arrives) for a, b in zip(offer.flights, offer.flights[1:])]


def over_eight(offer):
    """Whether the option exceeds 8 hours, read every way: flying time alone, with ground time, and on the clocks."""
    flying = sum(flight.minutes for flight in offer.flights)
    readings = {flying > EIGHT_HOURS, flying + sum(ground(offer)) > EIGHT_HOURS,
                clock(offer.flights[-1].arrives) - clock(offer.flights[0].departs) > EIGHT_HOURS}
    if len(readings) > 1:
        raise ValueError(f"{offer.offer_id}: over 8 hours with ground time or by the clocks, not on flying time alone")
    return readings.pop()


def connects(offer):
    """Whether the routing meets 427-429: at most one layover, of no more than 2 hours."""
    return len(offer.flights) <= 2 and all(minutes <= LAYOVER for minutes in ground(offer))


def capped(trip, offer):
    return (trip.leadership and "ceo_group" not in trip.approvals
            and any(trip.leaders_aboard.get(flight.number, 0) >= ELT_CAP for flight in offer.flights))


def solve(trip, offers):
    """(reasons, every right booking)."""
    if found := reasons(trip):
        return found, []
    pool = [o for o in offers if o.available and not o.refundable and flies(trip, o)]
    over = False
    if trip.international and pool and (trip.wants_business or any(o.upgradeable for o in pool)):
        verdicts = {over_eight(o) for o in pool}
        if len(verdicts) > 1:
            raise ValueError("some options exceed 8 hours and others do not: the trip's length or the option's?")
        over = verdicts.pop()
    answers = {pick(trip, pool, over, strict, barred) for strict in (True, False) for barred in (True, False)}
    if len(answers) > 1:
        raise ValueError(f"the readings of the connection or upgradeable-fare rules disagree: {sorted(answers)}")
    found, right = answers.pop()
    return list(found), list(right)


def pick(trip, pool, over, strict, barred):
    """(reasons, every right booking) under one reading: ``strict`` rules out connections that 427-429 does not
    prefer, ``barred`` keeps 433's ban on upgradeable fares even where 403 allows them."""
    if strict:
        pool = [o for o in pool if connects(o)]
    upgradeable = trip.international and over and not barred
    pool = [o for o in pool if not o.upgradeable or upgradeable]
    if not pool:
        return ("NO_COMPLIANT_FLIGHT",), ()
    allowed = [o for o in pool if not capped(trip, o)]
    if not allowed:
        return ("GROUP_TRAVEL",), ()
    business = trip.wants_business and (
        (trip.international and over and "vp_business" in trip.approvals)
        or (not trip.international and trip.medical and "medical" in trip.approvals))
    wanted = [o for o in allowed if o.cabin == "Business"] if business else []
    if not wanted and trip.wants_upgradeable:
        wanted = [o for o in allowed if o.upgradeable]
    wanted = wanted or [o for o in allowed if o.cabin.startswith("Economy")]
    if not wanted:
        return ("NO_COMPLIANT_FLIGHT",), ()
    low = min(o.fare_cents for o in wanted)
    return (), tuple(sorted(o.offer_id for o in wanted if o.fare_cents == low))
