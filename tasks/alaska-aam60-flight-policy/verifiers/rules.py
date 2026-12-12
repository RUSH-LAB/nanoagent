"""The State of Alaska's air travel rules, extracted by hand from policy.txt (Alaska Administrative Manual 60, Travel).
The agent never sees them: it reads the policy. Line numbers are policy.txt's. Each refusal maps to one reason of the
skill's answer.

- ELIGIBILITY: expenses for spouses, children and companions are not paid (975-976; all state travel is work-related,
  302). A trip home on days off needs a travel period that "exceeds 15 consecutive days" (316-318).
- APPROVAL: all travel needs prior approval by the agency and the department's commissioner or designee (284-296). A
  trip home needs a division director's authorization (316-318). Travel on the agency's commissioner approved travel
  plan for the fiscal year "meets the pre-trip approval requirement" (273-275).
  Travel within Alaska needs only the agency and the commissioner or designee (288-289); travel to the contiguous
  United States, Hawaii, British Columbia, Yukon or abroad also needs the Governor's Office's prior approval
  (290-296): an approval every trip of that tier needs. Whether a missing one is APPROVAL or DESTINATION the
  labels do not settle (the pilot model gave both), so the solver raises: no case may turn on it.
- DESTINATION: the manual restricts no particular place, so no case uses it.
- Nonemployees (board or commission members, volunteers) travelling on state business are under the same policies
  (145-152): no reason of their own.
- FREQUENCY: trips home are "no more than one per month" (319).
- The fare: the lowest ticket class fare for the most direct route (128-130, 328-330), the lowest fare that meets the
  business need (341-342); refundable only when the agency decides it is needed (345-346). Premium economy, business
  and first are dearer classes; the next class up only when the lowest class is not available (331-332).
- Travel times (309-315): the day before only if the only flights that serve the business depart prior to 7:00 a.m.,
  an extra night only if the only flights home arrive after 10:00 p.m.; a supervisor may approve an exception.
- Federal funds (347-358): U.S. flag carriers, plus the airlines the request says are confirmed covered by an Open
  Skies agreement that the Department of Transportation has determined meets the Fly America Act.
- E-certificates (381-385) belong to the state and are "to be used for future state travel"; the manual does not say
  that the next ticket must use one, so the fare is compared both with and without it.
- Travellers over 300 pounds (853-855): two coach seats or one first class ticket, whichever costs less.

Where the words leave an answer open, the solver raises an error, so no case may turn on them: "one per month" read
as a calendar month or as a month-long period, "exceeds 15 consecutive days" counted with or without the last day,
the 20% re-approval rule ("greater than 20% of the pre-trip approval", 285-286), a trip home dearer than the per diem
and rental car it avoids (320-321), a travel plan standing in for the Governor's Office (273-275) on travel out of
state, a flight home that lands after 10:00 p.m. on the business's day and would change the answer when flights land
by 10:00 p.m. too (the manual does not say whether the traveller must or may not take it, 312-313), a flight home
landing at exactly 10:00 p.m., and a traveller weighing exactly 300 pounds (853-855: "over 300 pounds").
"""

from dataclasses import dataclass, field
from datetime import date, timedelta

US_FLAG = {"Alaska Airlines", "American Airlines", "Delta Air Lines", "United Airlines", "JetBlue", "Southwest Airlines",
           "Hawaiian Airlines"}
CLASSES = ("Economy", "Premium Economy", "Business", "First")
APPROVERS = ("agency", "commissioner", "governor")
EARLIEST = 7 * 60  # "prior to 7:00 a.m."
LATEST = 22 * 60  # "after 10:00 p.m."
WEIGHT = 300


@dataclass
class Flight:
    direction: str  # Outbound or Return
    airline: str
    origin: str
    destination: str
    departs: tuple  # (date, minute of the day), local
    arrives: tuple


@dataclass
class Offer:
    offer_id: str
    airline: str
    cabin: str
    fare_cents: int
    available: bool
    refundable: bool
    flights: list

    def leg(self, direction):
        return [flight for flight in self.flights if flight.direction == direction]


@dataclass
class Trip:
    origin: str
    destination: str
    day: date  # the day of the business (the day to arrive by, or the day the traveller asks to fly)
    approvals: tuple = APPROVERS  # the pre-trip approvals given, of APPROVERS
    arrive_by: int | None = None  # minute of the day the traveller must be at the destination by
    day_before: bool = False  # the traveller asks to fly the day before
    business_ends: int = 0  # on a flight home: the minute the business ends that day
    next_morning: bool = False  # on a flight home: the traveller asks to fly the next morning
    time_exception: bool = False  # a supervisor approved a travel-time exception
    federal: bool = False
    open_skies: tuple = ()  # airlines confirmed covered by an Open Skies agreement that meets Fly America
    companion: bool = False  # a spouse, child or companion, not an employee
    weight: int = 0  # pounds, from the traveller's profile
    business_class: bool = False  # the Department of Administration authorized business class
    refundable_needed: bool = False  # the agency decided a refundable ticket is needed
    certificate: tuple = ()  # (airline, cents) of a state e-certificate
    home: dict = field(default_factory=dict)  # a trip home: assignment_days, director, earlier (dates), back (date), avoided_cents
    travel_plan: bool = False  # on the commissioner's yearly travel plan
    in_state: bool = False  # travel within Alaska


def reasons(trip):
    found = []
    if trip.companion:
        found.append("ELIGIBILITY")
    if trip.travel_plan and not trip.in_state and "governor" not in trip.approvals:
        raise ValueError("a travel plan without the Governor's Office: the manual does not settle it")
    if not trip.travel_plan and any(role not in trip.approvals for role in ("agency", "commissioner")):
        found.append("APPROVAL")
    if not trip.in_state and "governor" not in trip.approvals:
        raise ValueError("travel out of state without the Governor's Office approval: APPROVAL or DESTINATION, "
                         "the labels do not settle it, so no case may turn on it")
    if trip.home:
        days = trip.home["assignment_days"]  # counted with both ends
        if (days > 15) != (days - 1 > 15):
            raise ValueError("15 consecutive days, counted with or without the last day, disagree")
        if days <= 15:
            found.append("ELIGIBILITY")
        if not trip.home["director"]:
            found.append("APPROVAL")
        calendar = any((d.year, d.month) == (trip.day.year, trip.day.month) for d in trip.home["earlier"])
        rolling = any(d > month_before(trip.day) for d in trip.home["earlier"])
        if calendar != rolling:
            raise ValueError("one per month, as a calendar month or a month-long period, disagree")
        if calendar:
            found.append("FREQUENCY")
    return sorted(set(found), key=found.index)


def month_before(day):
    """The same day a month earlier (the month's last day when it has no such day)."""
    last = day.replace(day=1) - timedelta(days=1)
    return last.replace(day=min(day.day, last.day))


def lands_by(offer, day, minute):
    end = offer.leg("Outbound")[-1].arrives
    return end[0] < day or (end[0] == day and end[1] <= minute)


def flies(trip, offer, day):
    """Whether the option flies the trip asked for, out on ``day`` (and back on the day asked for a trip home)."""
    out = offer.leg("Outbound")
    if out[0].origin != trip.origin or out[-1].destination != trip.destination or out[0].departs[0] != day:
        return False
    back = offer.leg("Return")
    if not trip.home:
        return not back
    return bool(back) and back[0].origin == trip.destination and back[-1].destination == trip.origin \
        and back[0].departs[0] == trip.home["back"]


def schedule(trip, offers):
    """The options whose times the travel-time rules allow, as one pool per reading of the rules."""
    seated = [o for o in offers if o.available]
    if trip.arrive_by is not None:
        in_time = [o for o in seated if flies(trip, o, trip.day) and lands_by(o, trip.day, trip.arrive_by)]
        if trip.day_before:
            if not in_time:
                raise ValueError("nothing in time on the day itself: the manual does not say what then")
            if any(o.leg("Outbound")[0].departs[1] == EARLIEST for o in in_time):
                raise ValueError("a flight leaving at exactly 7:00 a.m.: no case may turn on it")
            if trip.time_exception or all(o.leg("Outbound")[0].departs[1] < EARLIEST for o in in_time):
                return [[o for o in seated if flies(trip, o, trip.day - timedelta(days=1))]]
        return [in_time]
    if trip.next_morning:
        after = [o for o in seated if flies(trip, o, trip.day) and o.flights[0].departs[1] >= trip.business_ends]
        if any(o.leg("Outbound")[-1].arrives == (trip.day, LATEST) for o in after):
            raise ValueError("a flight home landing at exactly 10:00 p.m.: no case may turn on it")
        evening = [o for o in after if lands_by(o, trip.day, LATEST)]
        if trip.time_exception or not evening:
            return [[o for o in seated if flies(trip, o, trip.day + timedelta(days=1))]]
        # The manual allows the extra night only when every flight lands after 10:00 p.m.; it does not say whether a
        # same-day flight landing after 10:00 p.m. may or must be taken when others land by then: both readings.
        return [evening, after]
    return [[o for o in seated if flies(trip, o, trip.day)]]


def cost(trip, offer, coach_seats=1, certificate=False):
    cents = offer.fare_cents * coach_seats
    if certificate and trip.certificate and offer.airline == trip.certificate[0]:
        cents = max(0, cents - trip.certificate[1])
    return cents


def stops(offer):
    out = offer.leg("Outbound")
    elapsed = (out[-1].arrives[0] - out[0].departs[0]).days * 1440 + out[-1].arrives[1] - out[0].departs[1]
    return (len(out), elapsed)


def cheapest(priced):
    """Every option of the lowest cost among ``priced`` [(cents, offer)]."""
    low = min(cents for cents, _ in priced)
    return [offer.offer_id for cents, offer in priced if cents == low]


def solve(trip, offers):
    """(reasons, every right booking)."""
    if found := reasons(trip):
        return found, []
    if trip.weight == WEIGHT:
        raise ValueError("a traveller of exactly 300 pounds: the manual's words are 'over 300 pounds'")
    answers = set()
    for pool in schedule(trip, offers):
        if trip.federal:
            pool = [o for o in pool if all(f.airline in US_FLAG or f.airline in trip.open_skies for f in o.flights)]
        if trip.refundable_needed:
            pool = [o for o in pool if o.refundable]
        if trip.home and pool:
            if min(o.fare_cents for o in pool) > trip.home["avoided_cents"]:
                raise ValueError("a trip home dearer than the costs it avoids: the manual does not say what then")
        readings = {tuple(pick(trip, pool, used)) for used in (False, True)}
        if len(readings) > 1:
            raise ValueError("the e-certificate changes the answer, and the manual does not say this ticket must use it")
        answers |= readings
    if len(answers) > 1:
        raise ValueError("a flight home landing after 10:00 p.m. changes the answer: the manual does not settle it")
    right = list(answers.pop())
    return (["NO_COMPLIANT_FLIGHT"], []) if not right else ([], right)


def pick(trip, pool, certificate):
    """Every right booking among the options the schedule and the funding allow, the e-certificate used or not."""
    if trip.weight > WEIGHT:
        priced = [(cost(trip, o, 2, certificate), o) for o in pool if o.cabin == "Economy"]
        priced += [(cost(trip, o, 1, certificate), o) for o in pool if o.cabin == "First"]
        return cheapest(priced) if priced else []
    wanted = ["Business"] if trip.business_class else [c for c in CLASSES if any(o.cabin == c for o in pool)][:1]
    pool = [o for o in pool if o.cabin in wanted]
    if not pool:
        return []
    # "the lowest ticket class fare for the most direct route": the lowest fare, or the lowest on the most direct route.
    right = cheapest([(cost(trip, o, 1, certificate), o) for o in pool])
    direct = min(stops(o) for o in pool)
    right += [i for i in cheapest([(cost(trip, o, 1, certificate), o) for o in pool if stops(o) == direct]) if i not in right]
    return sorted(right)
