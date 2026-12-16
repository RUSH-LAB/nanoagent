"""Texas A&M University-Corpus Christi's air travel rules, extracted by hand from policy.txt (the Travel Guidebook,
revised 2/23/2022). The agent never sees them: it reads the policy. Line numbers are policy.txt's. Each refusal maps
to one reason of the skill's answer.

- ELIGIBILITY: the university pays only for its business: personal travel is not reimbursed (112-115) and nothing
  personal goes on the travel card (190-191). State funds never pay for student travel (668, 832-833) nor for
  recruiting out-of-state students (835-839; in-state recruiting may use state funds). A spouse is paid only from
  local funds (366-367), and so is a guest of a prospective employee during the interview (335-336).
- APPROVAL: all university business travel is approved in Concur before the trip (127-130). A spouse needs the
  President/CEO's prior written approval (366-367). A guest of a prospective employee needs the Department Head's
  (or designee's) prior approval (335-336). Business or first class on local funds needs the appropriate
  Vice President's prior approval, given for a benefit or cost saving (491-493), unless a medical necessity is
  documented with Human Resources (493-494). A refundable fare booked outside CTP needs the department head's prior
  approval (498-500).
- DESTINATION: "Additional approval is necessary for the following locations" (130): travel to Austin on state funds
  for activities that involve obtaining or spending federal or state funds, or that impact federal or state policies,
  needs the President/CEO's (or designee's) prior approval (132-135): an approval for a particular place. Foreign
  travel needs its advance approval through Concur (145, 644-650, 663-666): every foreign trip needs it, whatever
  the place; whether a missing one is APPROVAL or DESTINATION the labels do not settle, so the solver raises. Washington, D.C. (137-143) needs
  only a notice to OSFR and the President/CEO ("must inform"), no approval: given, it is no reason.
- The fare: the most cost-effective arrangement (109-111), the itinerary that most efficiently (time and cost) serves
  the travel needs (473-475). On state funds: the STMP contract airline's fare if available, otherwise a documented
  exception (199-204, 477-480); business or first only if no seat is available in economy (480-481). On local funds:
  neither the STMP contract nor the travel card is required (219-223, 488-489). Federally funded travel: a US flag
  carrier, or a US carrier's code on a code-share (732-741, 752-753), the one exception being Open Skies agreements
  (754-760); lower cost is no exception (762-764). The flight number's airline code is the designator.

Where the words leave an answer open, the solver raises an error, so no case may turn on them: whether a cheaper
non-contract fare is itself a "valid exception" to the STMP contract on state funds (477-480); whether "available"
economy (481) means any economy seat on the day or one on a flight that serves the business; whether the STMP
contract binds sponsored research travel ("state or sponsored research must follow the STMP or sponsor project
guidelines", 378-379, 206-209); whether "most efficiently (time and cost)" (473) prefers a dearer flight with fewer
connections; business or first on a federal award ("may not be allowable on sponsored research accounts", 495-496);
a Vice President's approval for business without a stated benefit, cost saving or medical necessity (491-493);
whether an approver named in the request is the President's designee (135); and a state-funded trip to Washington,
D.C. for federal funds or policy whose notice to OSFR and the President/CEO was not given (137-143: a "must" that is
no approval, so neither APPROVAL nor DESTINATION under one reading).
"""

from dataclasses import dataclass, field
from datetime import date

# Airline designators of US flag carriers (Fly America, 733-741).
US_FLAG = {"AA", "AS", "B6", "DL", "F9", "G4", "HA", "NK", "SY", "UA", "WN"}
AUSTIN = {"AUS"}
WASHINGTON = {"DCA", "IAD"}
PREMIUM = ("Business", "First")


@dataclass
class Flight:
    code: str  # the flight number's airline designator, as UA in UA 1306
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
    refundable: bool
    available: bool
    contract: bool  # the STMP contract fare
    flights: list


@dataclass
class Trip:
    origins: tuple  # the airports the traveller may leave from
    destinations: tuple  # the airports that serve the business
    day: date  # the day to fly
    arrive_by: tuple | None = None  # (date, minute of the day) the traveller must land by
    funding: str = "state"  # state, local or federal (a federal sponsored research award)
    approvals: tuple = ("concur",)  # given: concur, foreign, president, vp, department_head, spouse
    personal: bool = False
    student: bool = False
    recruiting: str = ""  # in-state or out-of-state, when the trip recruits students
    spouse: bool = False
    foreign: bool = False
    austin_funding: bool = False  # in Austin for obtaining or spending funds or impacting policy (133-135)
    designee_unclear: bool = False  # an approver is named who might be the President's designee
    dc_funding: bool = False  # in Washington, D.C. for obtaining or spending federal funds or impacting policy (138-139)
    dc_notice: bool = False  # OSFR and the President/CEO were informed of the trip (139-143)
    candidate_guest: bool = False  # the traveller is a guest of a prospective employee at the interview (335-336)
    cabin: str = "Economy"  # the cabin asked for
    upgrade: bool = False  # on an economy request: any cabin the policy allows when economy has no seat
    fallback: bool = False  # on a business request: economy if the policy does not allow business
    benefit: bool = False  # business brings the university a benefit or cost saving (491)
    medical: bool = False  # a medical necessity documented with Human Resources (493-494)
    refundable: bool = False  # the traveller wants a refundable fare
    outside_ctp: bool = False
    open_skies: bool = False  # the foreign flight is confirmed covered by an Open Skies agreement
    extra: dict = field(default_factory=dict)


def premium_allowed(trip):
    """On local funds: whether business or first is allowed, and whether a missing approval is why it is not."""
    if trip.medical:
        return True, False
    if "vp" in trip.approvals:
        if not trip.benefit:
            raise ValueError("a Vice President's approval without a stated benefit: the guidebook does not settle it")
        return True, False
    return False, True


def reasons(trip):
    found = []
    if trip.designee_unclear:
        raise ValueError("an approver who might be the President's designee: the guidebook does not settle it")
    if trip.personal:
        found.append("ELIGIBILITY")
    if trip.funding == "state" and (trip.student or trip.recruiting == "out-of-state"):
        found.append("ELIGIBILITY")
    if trip.spouse:
        if trip.funding != "local":
            found.append("ELIGIBILITY")
        if "spouse" not in trip.approvals:
            found.append("APPROVAL")
    if trip.candidate_guest:
        if trip.funding != "local":
            found.append("ELIGIBILITY")
        if "department_head" not in trip.approvals:
            found.append("APPROVAL")
    if "concur" not in trip.approvals:
        found.append("APPROVAL")
    if trip.refundable and trip.outside_ctp and "department_head" not in trip.approvals:
        found.append("APPROVAL")
    if trip.cabin in PREMIUM and not trip.fallback:
        if trip.funding == "federal":
            raise ValueError("business on a federal award: 'may not be allowable', the guidebook does not settle it")
        if trip.funding == "local" and premium_allowed(trip)[1]:
            found.append("APPROVAL")
    if trip.funding == "state" and trip.austin_funding and set(trip.destinations) & AUSTIN \
            and "president" not in trip.approvals:
        found.append("DESTINATION")
    if trip.funding == "state" and trip.dc_funding and set(trip.destinations) & WASHINGTON and not trip.dc_notice:
        raise ValueError("Washington, D.C. on state funds without the notice to OSFR: a 'must inform' that is no approval")
    if trip.foreign and "foreign" not in trip.approvals:
        raise ValueError("foreign travel without its advance approval: APPROVAL or DESTINATION, the labels do not "
                         "settle it, so no case may turn on it")
    return sorted(set(found), key=found.index)


def flies(trip, offer):
    first, last = offer.flights[0], offer.flights[-1]
    if first.origin not in trip.origins or last.destination not in trip.destinations or first.departs[0] != trip.day:
        return False
    return trip.arrive_by is None or last.arrives <= trip.arrive_by


def stops(offer):
    return len(offer.flights)


def cheapest(pool):
    low = min(o.fare_cents for o in pool)
    return [o.offer_id for o in pool if o.fare_cents == low]


def solve(trip, offers):
    """(reasons, every right booking)."""
    if found := reasons(trip):
        return found, []
    timely = [o for o in offers if flies(trip, o)]
    pool = [o for o in timely if o.available]
    if trip.funding == "federal" and not trip.open_skies:
        pool = [o for o in pool if all(f.code in US_FLAG for f in o.flights)]
    if trip.refundable:
        pool = [o for o in pool if o.refundable]
    readings = set()
    for any_seat in (False, True):  # economy "available" (481): on the day at all, or on a flight that serves the trip
        economy_left = any(o.available and o.cabin == "Economy" for o in (offers if any_seat else timely)
                           if o.flights[0].departs[0] == trip.day)
        cabins = allowed_cabins(trip, economy_left)
        options = [o for o in pool if o.cabin in cabins]
        for stmp in contract_readings(trip):
            for direct in (False, True):
                readings.add(tuple(pick(options, stmp, direct)))
    if len(readings) > 1:
        raise ValueError(f"the guidebook's open wording changes the answer: {sorted(readings)}")
    right = list(readings.pop())
    return (["NO_COMPLIANT_FLIGHT"], []) if not right else ([], right)


def allowed_cabins(trip, economy_left):
    if trip.cabin == "Economy":
        if economy_left or not trip.upgrade:
            return ("Economy",)
        if trip.funding == "federal":
            raise ValueError("business on a federal award: 'may not be allowable', the guidebook does not settle it")
        if trip.funding == "local":
            return ("Economy",) + PREMIUM if premium_allowed(trip)[0] else ("Economy",)
        return ("Economy",) + PREMIUM
    if trip.funding == "local" and premium_allowed(trip)[0]:
        return (trip.cabin,)
    if trip.funding == "state" and not economy_left:
        return (trip.cabin,)
    return ("Economy",)  # a business request with economy accepted instead


def contract_readings(trip):
    """'strict': the contract fare whenever the contract airline has one; 'exception': a cheaper fare is a valid
    exception. Local funds need no contract (488-489); federal awards may or may not (378-379)."""
    if trip.funding == "state":
        return ("strict", "exception")
    if trip.funding == "federal":
        return ("none", "strict", "exception")
    return ("none",)


def pick(options, stmp, direct):
    if not options:
        return []
    if stmp == "strict" and any(o.contract for o in options):
        options = [o for o in options if o.contract]
    if direct:
        fewest = min(stops(o) for o in options)
        options = [o for o in options if stops(o) == fewest]
    return sorted(cheapest(options))
