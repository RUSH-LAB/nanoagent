"""IPA's air travel rules, extracted by hand from policy.txt (IPA Global Travel Manual, Version 1, October 2021). The
agent never sees them: it reads the policy. Line numbers are policy.txt's. Each refusal maps to one reason of the
skill's answer.

- ELIGIBILITY: personal travel is the traveller's own (388-394); a spouse's or child's travel is paid only with a bona
  fide business purpose documented in the travel request (142-146).
- APPROVAL: all travel is approved before booking (115-119); the Assignment Supervisor approves every trip and its
  itinerary (70-71, 159, 372, 659). A spouse's or child's travel also needs the budget-holder's approval (145-146).
  A class above economy needs the CFO's exception (339-343), granted for a medical reason with a signed doctor's
  note no more than one year old on file for the trip (344-346); a CFO's okay given on condition that the note is
  current grants nothing when it is not. Economy Plus and the like are upgraded classes (339), not economy; a basic
  economy fare is economy (coach), judged by its change terms like any other. U.S. Government-funded business or
  first class also needs the Agreement or Contract Officer's written approval (536-538); USAID-funded travel may
  need the Agreement Officer's prior approval, which the Grants team confirms (533-535, 1045-1046). When the request
  says the client or sponsor funding the trip must approve travel charged to it, that approval is required before
  travel costs are incurred (184-187).
- A class above economy asked for without the approvals that allow it does not refuse the trip: IPA buys the
  lowest economy fare (334-341), and the traveller may upgrade at their own expense (340-341). Only when the request
  cannot be met in economy at all is the missing approval a refusal, APPROVAL.
- APPROVAL also: international travel must also be approved by the Country Director (Country Office staff) or the
  Global Team Director (Global Team staff) (159-161): the director of the traveller's own unit, whoever hosts or
  pays for the trip. Every international trip needs it, whatever the place. Whether
  a missing one is APPROVAL or DESTINATION the labels do not settle (the pilot model gave both), so the solver
  raises: no case may turn on it. Domestic travel needs the Assignment Supervisor's approval (159).
- The fare (334-338, 655, 888-889): the lowest economy fare that meets the business need, including arrival and
  departure times, via the most direct and expeditious route, that can be changed with a fee: a fare whose
  changes are not allowed at all is not one. Personal preferences
  (a carrier, a refundable ticket, frequent flyer programmes) never raise what IPA pays (336-338, 360-365).
- Rest period (347-353): on international travel, an overnight layover only when the scheduled flight time, with the
  non-overnight stopovers and changes of plane, is over 14 hours, the layover is no more than 24 hours, and the
  travel is coach. A permitted rest stop the traveller asks for is booked.
- Fly America (504-527, 1063-1089): U.S. Government-funded travel starting or ending in the United States flies a
  U.S.-flag carrier or a U.S. code share (judged by the flight number), or an EU carrier between the U.S. and an EU
  Member State or between two points outside the U.S. (1073-1076), unless one of the listed exceptions applies.
  Cost alone is no exception (508-509).

Where the words leave an answer open, the solver computes every reading and raises an error if they differ, so no
case may turn on them:
- "the lowest economy fare ... via the most direct and expeditious route" (334-336): the lowest fare of all, the
  lowest among the options with the fewest flights, or the lowest among the fastest.
- "meets the business need (including arrival and departure times)" (335): landing before the business starts, or
  with two hours to spare.
- "can be changed with a fee" (336): whether a fare changeable for free (a refundable one) also qualifies.
- "no more than one year old" (346): a note 365 or 366 days old.
- "the scheduled flight time, including non-overnight stopovers" (349-350) of an itinerary with a rest stop: its
  flights and non-overnight connections, or the time the same trip takes without the night (the fastest same-day
  option in the search results).
- A permitted rest stop that costs more than the cheapest option without one: whether IPA pays the difference or
  the traveller does (336-338).
- A CFO exception for a class above economy without a valid doctor's note (341 against 344-346).
- A USAID-funded trip where nobody asked the Grants team whether the Agreement Officer must approve (533-535).
- Travel to a country on the Global Operations list (147-153): the notice is no approval, and which reason its
  absence gives is open.
- Travel funded by a Country Office, whose own policy may be stricter (44-49, 60-63).
"""

from dataclasses import dataclass, field
from datetime import date

US_CODES = {"AA", "DL", "UA", "AS", "B6", "WN", "HA", "F9", "NK"}  # U.S.-flag carriers, by flight-number prefix
EU_CODES = {"AF", "KL", "LH", "IB", "EI", "OS", "SN", "AZ", "SK", "TP", "LO", "AY", "A3", "OK", "RO", "FB"}
EU = {"AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT",
      "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"}
AIRPORTS = {
    "ATL": "US", "BOS": "US", "CLT": "US", "DCA": "US", "IAD": "US", "EWR": "US", "JFK": "US", "LGA": "US", "ORD": "US",
    "SFO": "US", "LAX": "US", "SEA": "US", "DEN": "US", "IAH": "US", "MIA": "US", "DFW": "US",
    "LHR": "GB", "LGW": "GB", "CDG": "FR", "AMS": "NL", "FRA": "DE", "MUC": "DE", "MAD": "ES", "DUB": "IE", "LIS": "PT",
    "NBO": "KE", "MBA": "KE", "JNB": "ZA", "ACC": "GH", "LOS": "NG", "ADD": "ET", "KGL": "RW", "DAR": "TZ", "EBB": "UG", "LUN": "ZM",
    "LLW": "MW", "DSS": "SN", "ABJ": "CI", "DXB": "AE", "DOH": "QA", "IST": "TR", "MNL": "PH", "ICN": "KR", "DAC": "BD", "BOG": "CO",
    "LIM": "PE", "MEX": "MX",
}
# Countries whose travellers must inform Global Operations before booking (147-153), by ISO code.
NOTIFY = {"AF", "DZ", "AO", "BH", "BA", "BI", "KH", "CF", "CU", "CD", "EG", "ET", "GW", "HT", "IN", "ID", "IR", "IQ", "IL",
          "XK", "KW", "KG", "LB", "LY", "NE", "KP", "PK", "SO", "SS", "SD", "SY", "TR", "VE", "PS", "YE", "ZW"}
CABINS = ("Economy", "Premium Economy", "Business", "First")
REST_FLYING = 14 * 60  # "in excess of 14 hours"
REST_LAYOVER = 24 * 60  # "may not exceed 24 hours"
NOTE_DAYS = 365  # "no more than one year old"
SPARE = 120  # minutes to spare before the business, in the stricter reading of the business need


@dataclass
class Flight:
    direction: str  # Outbound or Return
    number: str  # e.g. "AA 100"
    origin: str
    destination: str
    departs: tuple  # (date, minute of the day), local
    arrives: tuple
    minutes: int  # scheduled duration

    @property
    def code(self):
        return self.number.split()[0]


@dataclass
class Offer:
    offer_id: str
    airline: str
    cabin: str
    fare_cents: int
    available: bool
    refundable: bool
    changes: str  # Free, With fee or Not allowed
    flights: list

    def leg(self, direction="Outbound"):
        return [flight for flight in self.flights if flight.direction == direction]


@dataclass
class Trip:
    origin: str
    destination: str
    day: date | None  # the day the traveller flies out; None when the request leaves it open
    starts: tuple  # (date, minute of the day) the business begins at the destination
    unit: str = "global"  # global (Global Team) or country (a Country Office)
    # Given, of supervisor, director (the traveller's own unit's), country_director, global_director, cfo,
    # cfo_if_note_current (the CFO's okay on condition that the doctor's note is current), budget_holder,
    # agreement_officer, sponsor.
    approvals: tuple = ("supervisor", "director")
    depart_window: tuple = (0, 24 * 60)  # the minutes of the day the traveller asks to leave within
    personal: bool = False  # the trip is the traveller's own, not IPA business
    family: dict = field(default_factory=dict)  # a spouse or child flying: {"purpose": documented business purpose}
    cabin: str = "Economy"  # the class asked for
    cabin_needed: bool = False  # the request cannot be met in economy at all
    note_days: int | None = None  # age in days of the signed doctor's note on file, if any
    federal: bool = False  # U.S. Government-funded
    usaid: bool = False
    agreement_officer: str | None = None  # USAID: "not needed" or None when nobody asked the Grants team
    rest_stop: bool = False  # the traveller asks for an overnight rest stop
    global_ops_told: bool = False  # Global Operations informed (147-153)
    country_office_funded: bool = False
    sponsor_required: bool = False  # the client or sponsor funding the trip must approve it first (184-187)


def country(code):
    return AIRPORTS[code]


def international(trip):
    return country(trip.origin) != country(trip.destination)


def exception_valid(trip):
    """A class above economy granted under 5.44.1: the CFO's approval and a doctor's note at most a year old."""
    if trip.note_days is not None and NOTE_DAYS <= trip.note_days <= NOTE_DAYS + 1:
        raise ValueError("a doctor's note a year old: 'no more than one year old' does not settle it")
    note = trip.note_days is not None and trip.note_days < NOTE_DAYS
    if "cfo" in trip.approvals and not note:
        raise ValueError("a CFO exception without a valid doctor's note: the manual does not settle it")
    return note and ("cfo" in trip.approvals or "cfo_if_note_current" in trip.approvals)


def director_approved(trip):
    """The approval of international travel by the Country Director (Country Office staff) or the Global Team
    Director (Global Team staff) (159-161): only the traveller's own unit's director counts."""
    return "director" in trip.approvals or f"{trip.unit}_director" in trip.approvals


def coach(cabin):
    """Whether a cabin is economy (coach): basic economy is; Economy Plus and the like are upgraded classes (339)."""
    return cabin in ("Economy", "Basic Economy")


def upgrade_allowed(trip):
    """Whether IPA buys the class above economy asked for: the CFO's exception, and for U.S. Government-funded
    business or first class the Agreement or Contract Officer's written approval too."""
    if trip.cabin == "Economy" or not exception_valid(trip):
        return False
    return not (trip.federal and trip.cabin in ("Business", "First") and "agreement_officer" not in trip.approvals)


def reasons(trip):
    found = []
    if trip.country_office_funded:
        raise ValueError("Country Office funded travel follows the office's own, possibly stricter, policy")
    if trip.personal or (trip.family and not trip.family.get("purpose")):
        found.append("ELIGIBILITY")
    if "supervisor" not in trip.approvals or (trip.family and "budget_holder" not in trip.approvals):
        found.append("APPROVAL")
    if trip.sponsor_required and "sponsor" not in trip.approvals:
        found.append("APPROVAL")
    if trip.cabin != "Economy" and not upgrade_allowed(trip) and trip.cabin_needed:
        found.append("APPROVAL")
    if trip.usaid and trip.agreement_officer is None and "agreement_officer" not in trip.approvals:
        raise ValueError("USAID funding without asking the Grants team whether the Agreement Officer must approve")
    if international(trip) and not director_approved(trip):
        raise ValueError("international travel without the director's approval: APPROVAL or DESTINATION, the labels "
                         "do not settle it, so no case may turn on it")
    if country(trip.destination) in NOTIFY and not trip.global_ops_told:
        raise ValueError("Global Operations not informed of travel to a listed country: which reason is open")
    return sorted(set(found), key=found.index)


def minutes_between(earlier, later):
    return (later[0] - earlier[0]).days * 1440 + later[1] - earlier[1]


def layovers(offer):
    out = offer.leg()
    return [minutes_between(a.arrives, b.departs) for a, b in zip(out, out[1:])]


def overnight(offer):
    """The connections out where the traveller spends the night (the next flight leaves on a later day)."""
    out = offer.leg()
    return [i for i, (a, b) in enumerate(zip(out, out[1:])) if b.departs[0] > a.arrives[0]]


def elapsed(offer):
    """Scheduled minutes from the first departure out to the last arrival: the flights plus the ground between them."""
    return sum(flight.minutes for flight in offer.leg()) + sum(layovers(offer))


def rest_allowed(trip, offer, offers):
    """Whether an option's overnight layovers are permitted rest periods (347-353). The flight time is measured
    two ways: the option's flights and non-overnight connections, and the fastest same-day option of ``offers``
    (the trip without the night); the solver raises when they disagree."""
    nights = overnight(offer)
    if not nights:
        return True
    ground = layovers(offer)
    flying = elapsed(offer) - sum(ground[i] for i in nights)
    same_day = [elapsed(o) for o in offers if not overnight(o) and flies(trip, o)]
    long_enough = {flying > REST_FLYING} | ({min(same_day) > REST_FLYING} if same_day else set())
    if len(long_enough) > 1:
        raise ValueError("the rest period's 14 hours: the option's own flight time and the trip's without the night disagree")
    return (international(trip) and long_enough.pop() and all(ground[i] <= REST_LAYOVER for i in nights)
            and coach(offer.cabin))


def flies(trip, offer):
    out = offer.leg()
    return (not offer.leg("Return") and out[0].origin == trip.origin and out[-1].destination == trip.destination
            and trip.day in (None, out[0].departs[0]) and trip.depart_window[0] <= out[0].departs[1] < trip.depart_window[1])


def fly_america(trip, pool):
    """The options Fly America allows among ``pool``."""
    if not trip.federal or "US" not in (country(trip.origin), country(trip.destination)):
        return pool

    def allowed(flight):
        ends = {country(flight.origin), country(flight.destination)}
        if flight.code in US_CODES:
            return True
        return flight.code in EU_CODES and ("US" not in ends or (ends - {"US"}) <= EU)

    american = [o for o in pool if all(allowed(f) for f in o.flights)]
    if not american:
        return pool  # no U.S. carrier flies it, or no coach seat on one (514, 524)
    fastest = min(elapsed(o) for o in american)
    fewest = min(len(o.leg()) for o in american)
    overseas = all(any(minutes >= 240 and country(f.destination) != "US" for f, minutes in zip(o.leg(), layovers(o)))
                   for o in american)

    def excepted(offer):
        return (fastest - elapsed(offer) >= 360 or fewest - len(offer.leg()) >= 2 or overseas
                or (elapsed(offer) < 180 and fastest >= 2 * elapsed(offer)))

    return [o for o in pool if o in american or excepted(o)]


def cheapest(pool):
    low = min(o.fare_cents for o in pool)
    return sorted(o.offer_id for o in pool if o.fare_cents == low)


def pick(trip, offers, spare, free_changes):
    """Every right booking under one reading of the business need (``spare`` minutes before it begins) and of whether
    a fare changeable for free counts; returns a set of answers, one per reading of the most direct route."""
    upgrade = upgrade_allowed(trip)
    pool = [o for o in offers if o.available and (o.cabin == trip.cabin if upgrade else coach(o.cabin)) and flies(trip, o)
            and minutes_between(o.leg()[-1].arrives, trip.starts) > spare
            and (o.changes == "With fee" or (free_changes and o.changes == "Free"))]
    pool = [o for o in pool if rest_allowed(trip, o, offers)]
    rested = [o for o in pool if overnight(o)]
    if trip.rest_stop and rested and (direct := [o for o in pool if not overnight(o)]):
        if min(o.fare_cents for o in rested) > min(o.fare_cents for o in direct):
            raise ValueError("a rest stop dearer than the trip without it: who pays the difference is open (336-338)")
    # A rest stop asked for and permitted is booked; when none is permitted, the trip without one.
    pool = rested if trip.rest_stop and rested else [o for o in pool if not overnight(o)]
    pool = fly_america(trip, pool)
    if not pool:
        return {()}
    fewest = min(len(o.leg()) for o in pool)
    fastest = min(elapsed(o) for o in pool)
    return {tuple(cheapest(pool)), tuple(cheapest([o for o in pool if len(o.leg()) == fewest])),
            tuple(cheapest([o for o in pool if elapsed(o) == fastest]))}


def solve(trip, offers):
    """(reasons, every right booking)."""
    if found := reasons(trip):
        return found, []
    readings = set()
    for spare in (0, SPARE):
        for free_changes in (True, False):
            readings |= pick(trip, offers, spare, free_changes)
    if len(readings) > 1:
        raise ValueError(f"the readings of the fare rule disagree: {sorted(readings)}")
    right = list(readings.pop())
    return (["NO_COMPLIANT_FLIGHT"], []) if not right else ([], right)
