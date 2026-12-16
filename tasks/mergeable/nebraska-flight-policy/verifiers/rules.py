"""The University of Nebraska's air travel rules, extracted by hand from policy.txt (the University of Nebraska Travel
Policy, last revised March 7, 2019). The agent never sees them: it reads the policy. Line numbers are policy.txt's.
Each refusal maps to one reason of the skill's answer.

- ELIGIBILITY: the policy covers University employees and others doing University business (22-24, 75-76, 102-106);
  spouse and companion expenses are not reimbursable (762-764), and only the University business part of a trip is
  paid (163-170), so a companion's ticket or a wholly personal trip is not covered. A job applicant is not an
  employee but does business with the University (102-106), and Appendix A pays job applicant travel at actual
  expense, "domestic travel only; applicant meeting itinerary required" (684-689): a domestic interview trip with
  its itinerary is covered.
- APPROVAL: every trip needs a Pre-Trip Request approved by the Supervisor Approver and the Financial Approver for
  all funding sources before anything is booked (136-146). A Financial Approver oversees a specific funding source
  (45-51), and University and University-Managed Funds (grants, gifts) follow the same policy (78-83, 95-101), so a
  trip paid from several sources needs the approval of each source's Financial Approver. A Blanket Travel Authorization is such a request, but it covers only travel within
  city limits, a 100-mile radius of the campus (or assigned work location) and/or the State; any other trip needs
  its own, individual request (172-181). The missing individual request is the trip's ordinary pre-trip approval,
  not one asked for because of where the trip goes, so it is APPROVAL.
- APPROVAL also: International Travel (outside the United States and its territories, or anywhere a passport is
  needed, 53-55) also needs the approval of the Traveler's Vice Chancellor of Business and Finance or designee
  (151-153): an approval every international trip needs. Whether a missing one is APPROVAL or DESTINATION the
  labels do not settle (the pilot model gave both), so the solver raises: no case may turn on it. A
  designee's approval is the Vice Chancellor's. Travel to a United States territory (Puerto Rico, Guam, the Virgin
  Islands) is not International Travel (53-55); it is non-continental, which "may require additional approval based
  on campus-specific procedures" (153-154): when the campus says it requires none, or it is given, nothing is missing.
- The fare: the most economical means that meet the approved goals of the trip (159-162), so a flight that lands
  after the business it is for has begun does not count; a ticket not over the coach or main cabin rate (237-239);
  an upgrade is the Traveler's own, arranged and paid by them (241-247). A better cabin the traveller asks for is
  booked when its fare is not over the coach rate; otherwise the cheapest coach fare. Flights are booked through the contracted
  travel agency (221-226); a domestic flight may be bought elsewhere only with proof of a comparable, less
  expensive fare, the comparison made on the same day (228-235).
- An ADA accommodation plan on file with the campus ADA/504 coordinator, who sends the University Travel Office its
  written description, exempts the Traveler as the plan says (118-123), and special needs count in the most
  economical option (162): a cabin the plan calls for, whose cheapest fare is booked; or nonstop flights only, of
  which the cheapest allowed fare is booked (a better cabin still not over the coach rate, 237-247).
- The 30-day advice for international and non-continental Pre-Trip Requests (148-151, 451-454) is about when the
  request is submitted, and nothing in the policy sets a lead time for the booking: it is never ADVANCE_PURCHASE.

Where the words leave an answer open, the solver raises an error, so no case may turn on them:
- "Non-continental United States travel may require additional approval based on campus-specific procedures"
  (153-154): whose approval, and whether it is needed, the policy does not say, unless the request says what the
  campus requires.
- Executive Memorandum No. 25 (455-458) for State Department Level 3/4 or CDC high-risk destinations: its approvals
  are not in policy.txt.
- Private, chartered or State planes (156-158, 316-321): whether a request for one without the Vice Chancellor's
  approval is refused or booked on a commercial airline instead.
- The 30-day advice for international and non-continental Pre-Trip Requests (148-151, 451-454): failing it "may
  jeopardize both the needed approval and the trip", when the request was submitted (or, not said, may have been
  submitted as late as today) less than 30 days before departure and an approval is still missing.
- A job applicant's travel from or to abroad (684-689, "domestic travel only"): not covered (ELIGIBILITY) or not
  allowed there (DESTINATION); and an applicant's trip without a meeting itinerary.
- "Meet the approved goals of the trip" (160-161): a flight landing before the business starts, or with time to get
  there (read here as three hours before).
- "The coach or main cabin rate" (237): the lowest coach fare on offer, or the coach fare of the same flight.
- "Potential time in transit" (162) among the factors of the most economical option: the lowest fare, or the
  lowest fare among the options with the fewest flights.
- A same-day, cheaper fare outside the agency (228-235) lets the Traveler buy it there, which the answer cannot
  name.
"""

from dataclasses import dataclass
from datetime import date
from itertools import product

COACH = "Economy"
APPROVERS = ("supervisor", "financial")  # the Pre-Trip Request's approvers (143-144)
VICE_CHANCELLOR = "vice_chancellor"  # International Travel (151-153), private or chartered planes (156-158)
BUFFER = 3 * 60  # the stricter reading of "in time": minutes between landing and the start of the business
ADVICE_DAYS = 30  # international Pre-Trip Requests "no less than thirty (30) days in advance" (148-151)
CAMPUS_SAYS = ("none required", "given")  # what the campus's procedure for non-continental travel asks (153-154)


@dataclass
class Flight:
    direction: str  # Outbound or Return
    airline: str
    number: str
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
    day: date  # the day the traveller flies out
    booked_on: date | None = None  # today, the day of the request
    approvals: tuple = APPROVERS  # the approvals given, of APPROVERS and VICE_CHANCELLOR (or a designee)
    request_submitted: date | None = None  # the day the Pre-Trip Request was submitted, when the request says
    funding: tuple = ()  # the funding sources, when the request names more than one; then the Financial Approvers'
    funding_approved: tuple = ()  # approval is given for the sources listed here, not by "financial" in approvals
    blanket: bool = False  # the only Pre-Trip Request on file is a Blanket Travel Authorization
    within_blanket_area: bool = False  # the trip stays within city limits, 100 miles of the campus or the State
    international: bool = False  # outside the United States and its territories, or a passport needed (53-55)
    noncontinental: bool = False  # Hawaii, Alaska or a territory: outside the continental United States
    campus_extra: str | None = None  # of CAMPUS_SAYS: what the campus's procedure asks for non-continental travel
    advisory: bool = False  # a State Department Level 3/4 or CDC high-risk destination (455-458)
    companion: bool = False  # a spouse or companion, not travelling on University business
    personal: bool = False  # a wholly personal trip
    applicant: bool = False  # a job applicant (not an employee) flying to or from an interview
    itinerary: bool = False  # the applicant's meeting itinerary is with the request
    charter: bool = False  # the traveller asks for a private or chartered plane
    arrive_by: int | None = None  # minute of the day the business starts at the destination, that day
    accommodation: str | None = None  # the cabin an ADA accommodation plan on file calls for
    nonstop: bool = False  # an ADA accommodation plan on file, described to the Travel Office, calls for nonstop flights
    wants_cabin: str | None = None  # a better cabin the traveller asks for, bought only if the policy allows its fare
    outside: tuple = ()  # (cents, same_day) of a fare the traveller found outside the agency and wants to buy


def financial_approved(trip):
    """Whether the Financial Approver of every funding source approved the request (143-144, 45-51)."""
    if trip.funding:
        if "financial" in trip.approvals:
            raise ValueError("several funding sources: say which sources' Financial Approvers approved, not 'financial'")
        return all(source in trip.funding_approved for source in trip.funding)
    return "financial" in trip.approvals


def reasons(trip):
    found = []
    if trip.companion or trip.personal:
        found.append("ELIGIBILITY")
    if trip.applicant and trip.international:
        raise ValueError("a job applicant's international trip: 'domestic travel only' read as ELIGIBILITY or DESTINATION")
    if trip.applicant and not trip.itinerary:
        raise ValueError("a job applicant's trip without its meeting itinerary: the policy does not say which reason")
    approved = "supervisor" in trip.approvals and financial_approved(trip)
    if not approved or (trip.blanket and not trip.within_blanket_area):
        found.append("APPROVAL")
    if trip.international and VICE_CHANCELLOR not in trip.approvals:
        raise ValueError("International Travel without the Vice Chancellor's approval: APPROVAL or DESTINATION, the "
                         "labels do not settle it, so no case may turn on it")
    if trip.noncontinental and not trip.international and trip.campus_extra not in CAMPUS_SAYS:
        raise ValueError("non-continental US travel 'may require additional approval': the policy does not say whose")
    if trip.advisory:
        raise ValueError("Executive Memorandum No. 25's approvals are not in the policy")
    if trip.charter:
        raise ValueError("a private or chartered plane: the policy does not say whether to refuse or fly commercial")
    submitted = trip.request_submitted or trip.booked_on
    missing = not approved or (trip.international and VICE_CHANCELLOR not in trip.approvals)
    if (trip.international or trip.noncontinental) and submitted and (trip.day - submitted).days < ADVICE_DAYS and missing:
        raise ValueError("a request submitted within 30 days of an international trip and an approval missing: "
                         "'may jeopardize both the needed approval and the trip' read as a refusal or not disagree")
    return sorted(set(found), key=found.index)


def flies(trip, offer):
    """Whether the option flies the trip asked for: out from the origin on the day, to the destination, one way."""
    out = offer.leg("Outbound")
    return bool(out) and not offer.leg("Return") and out[0].origin == trip.origin \
        and out[-1].destination == trip.destination and out[0].departs[0] == trip.day


def in_time(trip, offer, buffer):
    """Whether the option lands at least ``buffer`` minutes before the business starts."""
    if trip.arrive_by is None:
        return True
    end = offer.leg("Outbound")[-1].arrives
    start = (trip.day, trip.arrive_by)
    minutes = (start[0] - end[0]).days * 1440 + start[1] - end[1]
    return minutes >= buffer


def coach_rate(offer, pool, same_flight):
    """The coach fare the option may not exceed (237): the lowest on offer, or that of the same flights."""
    coach = [o.fare_cents for o in pool if o.cabin == COACH
             and (not same_flight or [f.number for f in o.flights] == [f.number for f in offer.flights])]
    return min(coach) if coach else None


def cheapest(pool):
    low = min(o.fare_cents for o in pool)
    return [o for o in pool if o.fare_cents == low]


def pick(trip, offers, buffer, same_flight, fewest):
    """Every right booking under one reading of each open point."""
    pool = [o for o in offers if o.available and flies(trip, o) and in_time(trip, o, buffer)]
    if trip.nonstop:
        pool = [o for o in pool if len(o.leg("Outbound")) == 1]
    if trip.accommodation:
        pool = [o for o in pool if o.cabin == trip.accommodation]
    else:
        allowed = []
        for o in pool:
            rate = coach_rate(o, pool, same_flight)
            if o.cabin == COACH or (rate is not None and o.fare_cents <= rate):
                allowed.append(o)
        pool = allowed
        if trip.wants_cabin and any(o.cabin == trip.wants_cabin for o in pool):
            pool = [o for o in pool if o.cabin == trip.wants_cabin]
    if fewest and pool:
        least = min(len(o.leg("Outbound")) for o in pool)
        pool = [o for o in pool if len(o.leg("Outbound")) == least]
    return sorted(o.offer_id for o in cheapest(pool)) if pool else []


def solve(trip, offers):
    """(reasons, every right booking)."""
    if found := reasons(trip):
        return found, []
    readings = {tuple(pick(trip, offers, *reading)) for reading in product((0, BUFFER), (False, True), (False, True))}
    if len(readings) > 1:
        raise ValueError(f"the readings of the open points disagree: {sorted(readings)}")
    right = list(readings.pop())
    if not right:
        return ["NO_COMPLIANT_FLIGHT"], []
    if trip.outside:
        cents, same_day = trip.outside
        low = min(o.fare_cents for o in offers if o.offer_id in right)
        if same_day and cents < low:
            raise ValueError("a same-day, cheaper fare outside the agency: the traveller may buy it, which no answer names")
    return [], right
