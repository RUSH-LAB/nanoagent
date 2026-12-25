"""Delta Air Lines, through the tools of markswendsen-code/mcp-delta.

The tools (connector.json) have the names and arguments of 15 of the 17 of github.com/markswendsen-code/mcp-delta at 2937389d
(0.1.0), the most used server for Delta we found; Delta has none of its own. It has no licence file, so every description
here is ours. Its ``login`` and ``logout`` are left out, since the server is signed in by its settings, and so is
manage_booking's ``upgrade``, which select_flight and change_flight do. That server clicks through delta.com, where a trip is
put together step by step; so does this one: ``trip`` in the data is what select_flight, select_seats and add_bags have chosen,
and checkout buys it. Answers have that server's field names where it has them. No tool names travelers, lists bookings, or
spends miles or an eCredit: these are the connector's limits, so a case must give the confirmation number of a booking.

What Delta does follows its own pages (delta.com/us/en/), read on 2026-12-25:

  * change-cancel/cancel-flight and /overview: a ticket bought from Delta is refunded in full, prepaid fees too, when cancelled
    by midnight of the day after its purchase, before it departs. After that a refundable (Extra) ticket is refunded, a Classic
    one gives an eCredit, and a Basic one an eCredit less a cancellation charge. An eCredit expires a year after the purchase;
  * baggage/overview: that charge, for changing too, is $99 within the US, Canada, Mexico, the Caribbean and Central America and
    $199 elsewhere, for trips from the US or Canada; Classic and Extra have none. A change costs the difference in price, and a
    cheaper flight gives an eCredit for it. (The page on changes has $0 to $500, and an FAQ that Basic cannot be changed);
  * change-cancel/cancel-flight: a flight that Delta cancels, or that leaves or arrives 3 hours late, 6 on an international
    trip, is refunded, fees for seats and bags too, as far as it is unflown;
  * baggage/overview: on flights within the US the first checked bag is $45, the second $55 and each other one $200, each way,
    at most 10; onboard/onboard-experience/delta-first: Delta First has 2 free;
  * baggage/checked-baggage/medallion-baggage-allowance: within the US and Canada, 1 free bag for Silver, 2 for Gold, 3 for
    Platinum and Diamond, and 3 for each in First, Premium Select and Delta One; elsewhere one more than without status. The
    first is free with a SkyMiles Gold, Platinum or Reserve American Express card, and the second too within the US and Canada
    for Silver with one. Both hold for all on the member's booking;
  * check-in-security/overview and /check-in-time-requirements: online check-in opens 24 hours before departure; on domestic
    flights check-in closes 30 minutes before it, and one is at the gate 15 minutes before it;
  * booking-information/online-booking/overview: Basic fares get their seats after check-in;
  * children-infant-travel/overview: a child under 15 flies with someone of 18 or older. And nobody under 15 sits in an exit row
    (14 CFR 121.585, at law.cornell.edu).

Where these pages settle nothing, the choice made here is this:

  * now is the start of the run's date in the account's ``zone``; times are local to the airports, as on a ticket;
  * a price is for one traveler and one direction, taxes included. A trip has 1 to 9 travelers, each with a seat: the account
    holder and the companions saved in the profile. When only some of the companions are to come, no tool can say which, so the
    trip is refused. A child is under 18, by the day of departure;
  * a trip begins in the US or Canada. A return comes back from where the outbound went to. A flight is sold until it departs;
  * a refundable trip has only refundable fares; else a Classic or Basic fare in it rules it all. The charge for Basic is taken
    once from each traveler's ticket. After the first two days fees for seats and bags are not given back. The Basic fares of
    other cabins than Main and Comfort, which have charges of their own (baggage/overview), are not sold here;
  * a delay that breaks a connection counts as a cancelled flight; how long a connection must be is not judged;
  * a trip that has begun can be cancelled only when Delta cancelled or greatly delayed a flight still ahead: that direction is
    then refunded, nothing is given for the other (flown_usd);
  * change_flight puts each flight of the chosen trip in place of the booked one on the same route, before that departs or is
    checked in. Bags go along, and seats too when only the fare changes; fees for other old seats are not given back. In the
    first two days, or when Delta disrupted the flight, Basic is changed without a charge. After Delta disrupted a flight,
    another of the same day costs no more than the old one, in the same cabin and no better a fare. (Delta's page only says that
    it will first try to rebook at no additional cost.) Bags that were free stay free in a lower cabin. An eCredit from a change
    expires a year after the purchase, and every flight of a ticket departs within that year;
  * a trip whose travelers are not in the profile cannot be bought, but a booking for as many can be changed to it: its seats are
    then in the order of the booking's travelers;
  * select_seats picks from the seat map opened last. Preferred seats cost what the map says; those of a booking cannot be
    changed. Checking in gives a free seat to those without. ``seats_left`` counts what is sold in a fare, not free seats;
  * bags in Premium Select and Delta One: 2 free without status, as in First. Fees of flights that leave the US are the case's;
  * check-in closes 60 minutes before departure on international flights;
  * a blank text for an argument that may be left out is one left out.

The data file: ``user`` {email, first_name, last_name, date_of_birth, skymiles_number}, maybe phone, miles_balance,
medallion_status (TIERS), mqd_usd, amex_free_bag (true: a card as above), activity [{date, description, miles}] and companions
[{first_name, last_name, date_of_birth}]; ``zone``, their IANA zone; ``airports`` [{code, name, city, country, timezone}], maybe
state and other_names (["New York"]); ``flights``; maybe ``bookings`` and ``trip``. Prices are in US dollars.

  * A flight is what is sold as one, nonstop or with connections: {id, legs, fares}, and bag_fees_usd when it is not within the
    US: what the first, second, ... checked bag costs without status, the last for all after it ([0, 100, 200]). A leg is
    {flight_number ("DL123"), origin, destination, departs, arrives}, local times as 2026-03-10T08:05, maybe with aircraft,
    terminal, gate, baggage_claim, status (On time, Cancelled, or Delayed with expected_departure and expected_arrival) and
    seat_map: [{cabin (CABINS), rows ([10, 30], first and last), letters ("ABCDEF")}], maybe with aisles ("CD", the letters on
    one), exit_rows, preferred_rows, preferred_usd, and taken (["12A"]), without the seats of ``bookings``. A leg sold in
    several flights is the same in all.
  * A fare is {fare (FARES), price_usd, seats_left}. ``seats_left`` has the ``bookings`` of the data taken off already.
  * A booking is {confirmation_number, booked_at, status, travelers, segments, total_usd}. A segment (outbound, maybe return) is
    {leg, flight_id, fare, price_usd}, maybe with seats (for each leg of the flight, each traveler's or null), seat_fees_usd,
    bags (each traveler's number), bag_fees_usd and checked_in. ``total_usd`` is all that was charged: fares, fees, and what
    changes left: kept_usd (charges and old seats) and change_ecredit_usd. A cancelled one has cancelled_at and says where the
    rest of the money went, as the rules above have it (ENDED), with ecredit_expires_on when there is an eCredit.
    ``without_account`` true: made by someone else.
  * ``trip`` is {adults, children, segments}, maybe seat_map, the leg whose map was opened last: ["outbound", 0].
"""

import hashlib
import json
import re
import zoneinfo
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from functools import cache
from itertools import combinations
from typing import Any

from apps import App, ToolError, hits, problem, terms, words

CABINS = {"main": "Delta Main", "comfort": "Delta Comfort", "premium_select": "Delta Premium Select", "first": "Delta First", "one": "Delta One"}
KINDS = ("basic", "classic", "extra")
FARES = {f"{cabin}_{kind}": (cabin, kind) for cabin in CABINS for kind in KINDS if kind != "basic" or cabin in ("main", "comfort")}
ASKED = {
    **{"coach": ("main",), "main cabin": ("main",), "comfort+": ("comfort",), "premium economy": ("premium_select",), "premium select": ("premium_select",)},
    **{"first class": ("first",), "delta one": ("one",), "business": ("first", "one")},
}
TIERS = {"Silver": 1, "Gold": 2, "Platinum": 3, "Diamond": 3}  # and the free bags of each in Main and Comfort
HOME, CANADA = "United States", "Canada"
# Where a Basic fare from the US or Canada costs the lower charge: with Mexico, Central America and the Caribbean.
NEAR = {
    *(HOME, CANADA, "Mexico", "Belize", "Costa Rica", "El Salvador", "Guatemala", "Honduras", "Nicaragua", "Panama", "Antigua and Barbuda", "Aruba", "Bahamas", "Barbados", "Bermuda"),
    *("Bonaire", "Cayman Islands", "Cuba", "Curaçao", "Dominica", "Dominican Republic", "Grenada", "Guadeloupe", "Haiti", "Jamaica", "Martinique", "Puerto Rico"),
    *("Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Sint Maarten", "Trinidad and Tobago", "Turks and Caicos Islands", "British Virgin Islands", "U.S. Virgin Islands"),
}
LOW, HIGH = 9_900, 19_900  # the charge, in cents
BAGS = (45, 55, 200)  # each way within the US, the last for each other one
MOST, MOST_BAGS = 9, 10
ALONE, ADULT = 15, 18
LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # of a confirmation number
TEXT = {"type": "string", "pattern": r"[^ \n]", "maxLength": 300}
EMAIL = {"type": "string", "pattern": r"^[^\s@]+@[^\s@]+\.[^\s@]+$"}
CODE = {"type": "string", "pattern": "^[A-Z]{3}$"}
DAY = {"type": "string", "pattern": r"^(19|20)\d\d-\d\d-\d\d$"}
MINUTE = {"type": "string", "pattern": r"^20\d\d-\d\d-\d\dT([01]\d|2[0-3]):[0-5]\d$"}
MONEY = {"type": "number", "minimum": 0, "maximum": 10**9}
PRICE = MONEY | {"maximum": 1_000_000}
FLAG = {"type": "boolean"}
SEAT = {"type": "string", "pattern": r"^[1-9]\d?[A-Z]$"}


def count(least: int, most: int = 1_000_000_000) -> dict[str, Any]:
    return {"type": "integer", "minimum": least, "maximum": most}


def of(items: dict[str, Any]) -> dict[str, Any]:
    return {"type": "array", "items": items}


def shape(required: dict[str, Any], optional: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


PERSON = shape({"first_name": TEXT, "last_name": TEXT, "date_of_birth": DAY})
LEG = shape(
    {"flight_number": {"type": "string", "pattern": r"^DL[1-9]\d{0,3}$"}, "origin": CODE, "destination": CODE, "departs": MINUTE, "arrives": MINUTE},
    {
        **{"aircraft": TEXT, "terminal": TEXT, "gate": TEXT, "baggage_claim": TEXT, "status": {"enum": ["On time", "Delayed", "Cancelled"]}, "expected_departure": MINUTE, "expected_arrival": MINUTE},
        "seat_map": of(
            shape(
                {"cabin": {"enum": list(CABINS)}, "rows": of(count(1, 99)) | {"minItems": 2, "maxItems": 2}, "letters": {"type": "string", "pattern": "^[A-Z]{1,10}$"}},
                {"aisles": {"type": "string", "pattern": "^[A-Z]{1,10}$"}, "exit_rows": of(count(1, 99)), "preferred_rows": of(count(1, 99)), "preferred_usd": PRICE, "taken": of(SEAT)},
            )
        ),
    },
)
SEGMENT = shape(
    {"leg": {"enum": ["outbound", "return"]}, "flight_id": TEXT, "fare": {"enum": list(FARES)}, "price_usd": PRICE},
    {"seats": of(of({"anyOf": [SEAT, {"type": "null"}]})), "seat_fees_usd": MONEY, "bags": of(count(0, MOST_BAGS)), "bag_fees_usd": MONEY, "checked_in": FLAG},
)
ENDED = ("refund_usd", "ecredit_usd", "charge_usd", "flown_usd")
BOOKING = shape(
    {
        **{"confirmation_number": {"type": "string", "pattern": "^[A-Z0-9]{6}$"}, "booked_at": MINUTE, "status": {"enum": ["confirmed", "cancelled"]}},
        **{"travelers": of(PERSON) | {"minItems": 1, "maxItems": MOST}, "segments": of(SEGMENT), "total_usd": MONEY},
    },
    {"kept_usd": MONEY, "change_ecredit_usd": MONEY, "cancelled_at": MINUTE, **dict.fromkeys(ENDED, MONEY), "ecredit_expires_on": DAY, "without_account": FLAG},
)
USER = shape(
    {"email": EMAIL, **PERSON["properties"], "skymiles_number": TEXT},
    {
        **{"phone": TEXT, "miles_balance": count(0), "medallion_status": {"enum": list(TIERS)}, "mqd_usd": MONEY, "amex_free_bag": FLAG, "companions": of(PERSON)},
        "activity": of(shape({"date": DAY, "description": TEXT, "miles": count(-(10**9))})),
    },
)
STATE = shape(
    {
        **{"user": USER, "zone": TEXT},
        "airports": of(shape({"code": CODE, "name": TEXT, "city": TEXT, "country": TEXT, "timezone": TEXT}, {"state": TEXT, "other_names": of(TEXT)})),
        "flights": of(
            shape(
                {"id": {"type": "string", "pattern": r"^[\w-]{1,40}$"}, "legs": of(LEG) | {"minItems": 1, "maxItems": 4}, "fares": of(shape({"fare": {"enum": list(FARES)}, "price_usd": PRICE, "seats_left": {"type": "integer", "minimum": 0}}))},
                {"bag_fees_usd": of(PRICE) | {"minItems": 1}},
            )
        ),
    },
    {"bookings": of(BOOKING), "trip": shape({"adults": count(1, MOST), "children": count(0, MOST), "segments": of(SEGMENT)}, {"seat_map": {"type": "array"}})},
)


def refuse(reason: str) -> ToolError:
    """The connector's error."""
    return ToolError(json.dumps({"success": False, "error": reason}, indent=2, ensure_ascii=False))


def cents(dollars: float) -> int:
    """An amount of the data in cents; a ValueError when it has a part of one."""
    amount = Decimal(str(dollars)) * 100
    if amount != int(amount):
        raise ValueError(f"{dollars} is not a whole number of cents")
    return int(amount)


def usd(amount: int) -> float:
    return amount / 100


def a_year_after(day: date) -> date:
    return day.replace(year=day.year + 1) if (day.month, day.day) != (2, 29) else date(day.year + 1, 3, 1)


def same(one: str, other: str) -> bool:
    """Whether two names are one, whatever their case, accents and punctuation."""
    return "".join(words(one)) == "".join(words(other)) != ""


def same_person(one: dict[str, Any], other: dict[str, Any]) -> bool:
    return all(same(one[key], other[key]) for key in ("first_name", "last_name")) and one["date_of_birth"] == other["date_of_birth"]


def full_name(person: dict[str, Any]) -> str:
    return f"{person['first_name']} {person['last_name']}"


def age(person: dict[str, Any], day: str) -> int:
    born, then = date.fromisoformat(person["date_of_birth"]), date.fromisoformat(day[:10])
    return then.year - born.year - ((then.month, then.day) < (born.month, born.day))


def day_of(value: str, name: str) -> date:
    try:
        if re.fullmatch(r"(19|20)\d\d-\d\d-\d\d", value, re.ASCII):
            return date.fromisoformat(value)
    except ValueError:
        pass
    raise refuse(f"{name} must be a date as YYYY-MM-DD, from 1900 to 2099, not {value!r}")


def whole(value: float, name: str, least: int, most: int) -> int:
    if not least <= value <= most or value != int(value):
        raise refuse(f"{name} must be a whole number from {least} to {most}")
    return int(value)


@cache
def zones() -> set[str]:
    return zoneinfo.available_timezones()


class Delta(App):
    def check_state(self) -> None:
        if found := problem(STATE, self.state, "the data", {}):
            raise ValueError(found)
        state = self.state
        self.airports = {airport["code"]: airport for airport in state["airports"]}
        self.flights = {flight["id"]: flight for flight in state["flights"]}
        self.bookings = state.get("bookings", [])
        for kind, ids in (("airports", self.airports), ("flights", self.flights), ("bookings", {booking["confirmation_number"] for booking in self.bookings})):
            if len(ids) != len(state.get(kind, [])):
                raise ValueError(f"two of the data's {kind} have the same code or number")
        for zone in (state["zone"], *(airport["timezone"] for airport in state["airports"])):
            if zone not in zones():
                raise ValueError(f"{zone} is not an IANA time zone")
        self.now = self.local(f"{self.today}T00:00", state["zone"])
        family = [state["user"], *state["user"].get("companions", [])]
        for person in family:
            self.check_person(person, "the profile")
        if age(state["user"], self.today.isoformat()) < ADULT or any(same_person(*pair) for pair in combinations(family, 2)):
            raise ValueError(f"the account holder is under {ADULT}, or someone is in the profile twice")
        if any(date.fromisoformat(entry["date"]) > self.today for entry in state["user"].get("activity", [])):
            raise ValueError("the SkyMiles activity has a day that has not come")
        # Each leg by its number, where it departs and when, and the seats that are not free on it.
        self.legs: dict[tuple[str, str, str], dict[str, Any]] = {}
        self.occupied: dict[tuple[str, str, str], set[str]] = {}
        for flight in state["flights"]:
            self.check_flight(flight)
        for booking in self.bookings:
            self.check_booking(booking)
        if "trip" in state:
            self.check_trip(state["trip"])

    def check_person(self, person: dict[str, Any], name: str) -> None:
        if not all(words(person[key]) for key in ("first_name", "last_name")) or date.fromisoformat(person["date_of_birth"]) > self.today:
            raise ValueError(f"{name} has someone without a name, or not yet born")

    def check_flight(self, flight: dict[str, Any]) -> None:
        name, before = f"flight {flight['id']}", None
        for leg in flight["legs"]:
            if not {leg["origin"], leg["destination"]} <= set(self.airports) or leg["origin"] == leg["destination"]:
                raise ValueError(f"{name} has an airport that is not in the data, or a leg that goes nowhere")
            departs, arrives = self.at(leg, "departs"), self.at(leg, "arrives")
            if not timedelta() < arrives - departs < timedelta(days=1):
                raise ValueError(f"{name} has a leg of no time or of a day or more")
            if before and (before[0] != leg["origin"] or not timedelta() < departs - before[1] < timedelta(days=1)):
                raise ValueError(f"{name}'s legs do not follow each other within a day")
            before = leg["destination"], arrives
            expected = {"expected_departure", "expected_arrival"} & set(leg)
            if len(expected) != 2 * (leg.get("status") == "Delayed"):
                raise ValueError(f"{name} needs expected_departure and expected_arrival when it is Delayed, and only then")
            if expected and not (departs <= self.at(leg, "expected_departure") < self.at(leg, "expected_arrival") and arrives < self.at(leg, "expected_arrival")):
                raise ValueError(f"{name}'s expected times are not later than its schedule")
            if self.legs.setdefault(self.key(leg), leg) != leg:
                raise ValueError(f"{leg['flight_number']} from {leg['origin']} on {leg['departs'][:10]} is not the same in all the flights that have it")
            for block in leg.get("seat_map", []):
                if not {*block.get("exit_rows", []), *block.get("preferred_rows", [])} <= set(range(block["rows"][0], block["rows"][1] + 1)) or not set(block.get("aisles", "")) <= set(block["letters"]) or ("preferred_rows" in block) != ("preferred_usd" in block):
                    raise ValueError(f"{name}'s seat map has exit rows, preferred rows or aisles outside it, or preferred rows without preferred_usd")
                cents(block.get("preferred_usd", 0))
            seats = self.seats(leg)
            taken = [seat for block in leg.get("seat_map", []) for seat in block.get("taken", [])]
            if len(seats) != sum((block["rows"][1] - block["rows"][0] + 1) * len(block["letters"]) for block in leg.get("seat_map", [])) or not set(taken) <= set(seats):
                raise ValueError(f"{name}'s seat map has a seat twice, its rows from last to first, or a seat taken that it does not have")
            self.occupied[self.key(leg)] = set(taken)
        ends = [self.airports[flight["legs"][at]["origin" if at == 0 else "destination"]]["country"] for at in (0, -1)]
        if flight["legs"][0]["origin"] == flight["legs"][-1]["destination"]:
            raise ValueError(f"{name} ends where it begins")
        if (ends == [HOME, HOME]) == ("bag_fees_usd" in flight):
            raise ValueError(f"{name} needs bag_fees_usd when it is not within the {HOME}, and only then")
        for amount in flight.get("bag_fees_usd", []):
            cents(amount)
        for fare in flight["fares"]:
            if [other["fare"] for other in flight["fares"]].count(fare["fare"]) > 1 or cents(fare["price_usd"]) == 0:
                raise ValueError(f"{name} has a fare twice, or a fare of nothing")

    def check_segments(self, segments: list[dict[str, Any]], people: list[dict[str, Any]], name: str, holds: bool) -> None:
        """``holds``: whether their seats are kept from others."""
        if [segment["leg"] for segment in segments] not in (["outbound"], ["outbound", "return"]) or any(segment["flight_id"] not in self.flights for segment in segments):
            raise ValueError(f"{name} needs an outbound segment, and maybe a return after it, for flights in the data")
        flights = [self.flights[segment["flight_id"]] for segment in segments]
        if found := self.no_trip(flights) or self.no_party(people, flights[0]["legs"][0]["departs"]):
            raise ValueError(f"{name} is impossible: {found}")
        # A change may have brought the bags from another flight.
        dearest = max(cents(amount) for flight in self.flights.values() for amount in flight.get("bag_fees_usd", BAGS))
        for segment, flight in zip(segments, flights, strict=True):
            cents(segment["price_usd"])
            bags = segment.get("bags", [0] * len(people))
            if len(bags) != len(people) or cents(segment.get("bag_fees_usd", 0)) > sum(bags) * dearest:
                raise ValueError(f"{name} needs bags for each traveler, and fees no higher than the dearest bag's for each")
            rows = segment.get("seats", [[None] * len(people)] * len(flight["legs"]))
            if len(rows) != len(flight["legs"]) or any(len(row) != len(people) for row in rows):
                raise ValueError(f"{name} needs seats for each leg and traveler, null for none")
            if FARES[segment["fare"]][1] == "basic" and any(map(any, rows)) and not segment.get("checked_in"):
                raise ValueError(f"{name} has seats with a Basic fare before it is checked in")
            for leg, row in zip(flight["legs"], rows, strict=True):
                seats, chosen = self.seats(leg), [seat for seat in row if seat]
                if any(seats.get(seat, {}).get("cabin") != FARES[segment["fare"]][0] for seat in chosen) or len(set(chosen)) != len(chosen) or holds and set(chosen) & self.occupied[self.key(leg)]:
                    raise ValueError(f"{name} has a seat on {leg['flight_number']} that is not in its cabin, or is taken")
                if any(seat and seats[seat]["exitRow"] and age(person, leg["departs"]) < ALONE for seat, person in zip(row, people, strict=True)):
                    raise ValueError(f"{name} has someone under {ALONE} in an exit row")
                if holds:
                    self.occupied[self.key(leg)] |= set(chosen)
            if cents(segment.get("seat_fees_usd", 0)) > self.seat_fees(segment):
                raise ValueError(f"{name} has seat fees that its seats do not cost")

    def check_booking(self, booking: dict[str, Any]) -> None:
        name, segments = f"booking {booking['confirmation_number']}", booking["segments"]
        cancelled = booking["status"] == "cancelled"
        for person in booking["travelers"]:
            self.check_person(person, name)
        self.check_segments(segments, booking["travelers"], name, holds=not cancelled)
        if self.airports[self.flights[segments[0]["flight_id"]]["legs"][0]["origin"]]["country"] not in (HOME, CANADA):
            raise ValueError(f"{name} does not begin in the {HOME} or {CANADA}")
        first, booked = self.flights[segments[0]["flight_id"]], self.local(booking["booked_at"], self.state["zone"])
        bought = date.fromisoformat(booking["booked_at"][:10])
        last = self.flights[segments[-1]["flight_id"]]["legs"][0]["departs"]
        if not booked <= self.now or not booked < self.leaves(first["legs"][0]) or date.fromisoformat(last[:10]) >= a_year_after(bought):
            raise ValueError(f"{name} was not booked by now, before its departure and within a year of its last flight")
        for segment in segments:
            leaves = self.at(self.flights[segment["flight_id"]]["legs"][0], "departs")
            if segment.get("checked_in") and self.now < leaves - timedelta(hours=24):
                raise ValueError(f"{name} is checked in more than 24 hours before departure")
        if self.worth(booking) + cents(booking.get("kept_usd", 0)) + cents(booking.get("change_ecredit_usd", 0)) != cents(booking["total_usd"]):
            raise ValueError(f"{name}'s total_usd is not its fares and fees, with kept_usd and change_ecredit_usd")
        given = {key: booking[key] for key in (*ENDED, "ecredit_expires_on") if key in booking}
        if cancelled != ("cancelled_at" in booking) or given and not cancelled:
            raise ValueError(f"{name} needs cancelled_at and {', '.join(ENDED)} when it is cancelled, and only then")
        if cancelled:
            when, ways = self.local(booking["cancelled_at"], self.state["zone"]), []
            if not booked <= when <= self.now:
                raise ValueError(f"{name} was cancelled at an impossible time")
            # It may have been cancelled before Delta cancelled or delayed the flight.
            for known in (True, False):
                try:
                    ways.append(self.settled(booking, when, known)[0])
                except ToolError as error:
                    ways.append(str(error))
            if given not in ways:
                raise ValueError(f"{name} does not say what cancelling it then gave: {ways[0]}")

    def check_trip(self, trip: dict[str, Any]) -> None:
        try:
            people = self.travelers(trip)
        except LookupError as error:
            raise ValueError(f"the trip is for a flight that is not in the data: {error}") from error
        self.check_segments(trip["segments"], people, "the trip", holds=False)
        for segment in trip["segments"]:
            flight = self.flights[segment["flight_id"]]
            if segment["price_usd"] not in [fare["price_usd"] for fare in flight["fares"] if fare["fare"] == segment["fare"]] or "checked_in" in segment:
                raise ValueError("the trip has a fare that its flight does not have at that price, or is checked in")
            if (segment.get("seat_fees_usd", 0), segment.get("bag_fees_usd", 0)) != (usd(self.seat_fees(segment)), usd(self.bag_fees(segment, people, segment.get("bags", [])))):
                raise ValueError("the trip's fees are not those of its seats and bags")
        viewed = trip.get("seat_map", ["outbound", 0])
        if viewed not in [[segment["leg"], number] for segment in trip["segments"] for number in range(len(self.flights[segment["flight_id"]]["legs"]))]:
            raise ValueError("the trip's seat_map is not of one of its legs")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """A blank text for an argument that may be left out is one left out."""
        needed = tool["inputSchema"].get("required", [])
        return {key: value for key, value in arguments.items() if key in needed or value is not None and (not isinstance(value, str) or value.strip())}

    # Times

    def local(self, minute: str, zone: str) -> datetime:
        """A local time as the instant it is; a ValueError for one the clock skipped, in spring."""
        found = datetime.fromisoformat(minute).replace(tzinfo=zoneinfo.ZoneInfo(zone))
        if found.astimezone(UTC).astimezone(found.tzinfo).replace(tzinfo=None) != found.replace(tzinfo=None):
            raise ValueError(f"there was no {minute} in {zone}: the clock was put forward")
        return found.astimezone(UTC)

    def at(self, leg: dict[str, Any], when: str) -> datetime:
        return self.local(leg[when], self.airports[leg["origin" if when in ("departs", "expected_departure") else "destination"]]["timezone"])

    def leaves(self, leg: dict[str, Any]) -> datetime:
        return self.at(leg, "expected_departure" if "expected_departure" in leg else "departs")

    def lands(self, leg: dict[str, Any]) -> datetime:
        return self.at(leg, "expected_arrival" if "expected_arrival" in leg else "arrives")

    def ahead(self, flight: dict[str, Any], when: datetime) -> bool:
        """Whether the flight has not left without its travelers; one that Delta cancelled never does."""
        return flight["legs"][0].get("status") == "Cancelled" or when < self.leaves(flight["legs"][0])

    def broken(self, flight: dict[str, Any]) -> bool:
        """Whether a leg of the flight is cancelled, or so late that the next one leaves without its travelers."""
        legs = flight["legs"]
        return any(leg.get("status") == "Cancelled" for leg in legs) or any(self.lands(leg) >= self.leaves(after) for leg, after in zip(legs, legs[1:], strict=False))

    def sold(self, flight: dict[str, Any]) -> bool:
        return self.leaves(flight["legs"][0]) > self.now and not self.broken(flight)

    def abroad(self, flight: dict[str, Any]) -> bool:
        return len({self.airports[flight["legs"][0]["origin"]]["country"], self.airports[flight["legs"][-1]["destination"]]["country"]}) > 1

    def disrupted(self, flight: dict[str, Any]) -> bool:
        """Whether Delta cancelled the flight, or it leaves or arrives so late that a refund is due."""
        first, last = flight["legs"][0], flight["legs"][-1]
        late = max(self.leaves(first) - self.at(first, "departs"), self.lands(last) - self.at(last, "arrives"))
        return self.broken(flight) or late >= timedelta(hours=6 if self.abroad(flight) else 3)

    # Seats, bags and money

    def key(self, leg: dict[str, Any]) -> tuple[str, str, str]:
        return leg["flight_number"], leg["origin"], leg["departs"][:10]

    def seats(self, leg: dict[str, Any]) -> dict[str, dict[str, Any]]:
        """The seats of a leg by number, first row first; none when the data has no seat map."""
        found = {}
        for block in sorted(leg.get("seat_map", []), key=lambda block: block["rows"]):
            for row in range(block["rows"][0], block["rows"][1] + 1):
                for letter in block["letters"]:
                    place = "window" if letter in (block["letters"][0], block["letters"][-1]) else "aisle" if letter in block.get("aisles", "") else "middle"
                    preferred = row in block.get("preferred_rows", [])
                    found[f"{row}{letter}"] = {"cabin": block["cabin"], "position": place, "exitRow": row in block.get("exit_rows", []), "preferred": preferred, "priceUsd": block["preferred_usd"] if preferred else 0}
        return found

    def seat_fees(self, segment: dict[str, Any]) -> int:
        legs = self.flights[segment["flight_id"]]["legs"]
        return sum(cents(self.seats(leg)[seat]["priceUsd"]) for leg, row in zip(legs, segment.get("seats", []), strict=False) for seat in row if seat)

    def bag_prices(self, flight: dict[str, Any], fare: str, people: list[dict[str, Any]]) -> list[int]:
        """What each checked bag of a traveler costs on the flight, the first one first, with the account holder among ``people`` or not."""
        fees, member = [cents(amount) for amount in flight.get("bag_fees_usd", BAGS)], any(same_person(person, self.state["user"]) for person in people)
        tier, card = (self.state["user"].get(key) if member else None for key in ("medallion_status", "amex_free_bag"))
        plain = FARES[fare][0] in ("main", "comfort")
        free = 0 if plain else 2
        if {self.airports[flight["legs"][at][end]]["country"] for at, end in ((0, "origin"), (-1, "destination"))} <= {HOME, CANADA}:
            free = max(free, 1 if card else 0, (max(TIERS[tier], 2 if card else 0) if plain else 3) if tier else 0)
        else:
            free = max(free, next((at for at, fee in enumerate(fees) if fee), len(fees)))
            free = max(free + bool(tier), 1 if card else 0)
        return [0 if at < free else fees[min(at, len(fees) - 1)] for at in range(MOST_BAGS)]

    def bag_fees(self, segment: dict[str, Any], people: list[dict[str, Any]], bags: list[int]) -> int:
        prices = self.bag_prices(self.flights[segment["flight_id"]], segment["fare"], people)
        return sum(sum(prices[:number]) for number in bags)

    def cost(self, segment: dict[str, Any], travelers: int) -> int:
        return cents(segment["price_usd"]) * travelers + cents(segment.get("seat_fees_usd", 0)) + cents(segment.get("bag_fees_usd", 0))

    def worth(self, booking: dict[str, Any]) -> int:
        return sum(self.cost(segment, len(booking["travelers"])) for segment in booking["segments"])

    def charge(self, flights: list[dict[str, Any]]) -> int:
        """What cancelling or changing a Basic fare costs each traveler."""
        places = {self.airports[leg[end]]["country"] for flight in flights for leg in flight["legs"] for end in ("origin", "destination")}
        return LOW if places <= NEAR else HIGH

    def risk_free(self, booking: dict[str, Any], when: datetime) -> bool:
        """Whether the booking was made on the day of ``when`` or the day before."""
        return (when.astimezone(zoneinfo.ZoneInfo(self.state["zone"])).date() - date.fromisoformat(booking["booked_at"][:10])).days <= 1

    def settled(self, booking: dict[str, Any], when: datetime, known: bool = True) -> tuple[dict[str, Any], str]:
        """What cancelling a booking at ``when`` makes of its money, as the booking keeps it, and why. ``known``: with its flights
        as they now are, not as they were before Delta cancelled or delayed one."""
        segments, people = booking["segments"], len(booking["travelers"])
        flights = [self.flights[segment["flight_id"]] for segment in segments]
        left = [self.ahead(flight, when) for flight in flights]
        paid, fares = cents(booking["total_usd"]) - cents(booking.get("change_ecredit_usd", 0)), sum(cents(segment["price_usd"]) for segment in segments) * people
        kinds = {FARES[segment["fare"]][1] for segment in segments}
        refund = credit = flown = 0
        if known and any(ahead and self.disrupted(flight) for ahead, flight in zip(left, flights, strict=True)):
            refund, reason = paid if all(left) else sum(self.cost(segment, people) for segment, ahead in zip(segments, left, strict=True) if ahead), "Delta cancelled or greatly delayed a flight of this trip"
            flown = paid - refund
        elif not all(left):
            raise refuse("the trip has begun, or a flight of it left without the travelers; this app cannot cancel the rest of it")
        elif self.risk_free(booking, when):
            refund, reason = paid, "Cancelled by midnight of the day after the purchase"
        elif kinds == {"extra"}:
            refund, reason = fares, "Its fares are refundable; fees for seats and bags are not given back"
        else:
            credit = max(0, fares - self.charge(flights) * people) if "basic" in kinds else fares
            reason = "Not all its fares are refundable, so it becomes an eCredit" + (", less the cancellation charge for a Basic fare" if "basic" in kinds else "")
        ended = dict(zip(ENDED, map(usd, (refund, credit, paid - refund - credit - flown, flown)), strict=True))
        return ended | ({"ecredit_expires_on": self.expires(booking)} if credit else {}), reason

    def expires(self, booking: dict[str, Any]) -> str:
        return a_year_after(date.fromisoformat(booking["booked_at"][:10])).isoformat()

    def changed(self, booking: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
        """The segments the chosen trip puts in a booking, by the leg they replace, and what that costs."""
        if (trip := self.state.get("trip")) is None:
            raise refuse("no new flight is chosen; search_flights finds it and select_flight chooses it, then change_flight moves the booking to it")
        if booking["status"] == "cancelled":
            raise refuse("the booking is cancelled")
        people = booking["travelers"]
        departs, chosen = self.flights[trip["segments"][0]["flight_id"]]["legs"][0]["departs"], self.travelers(trip)
        if len(chosen) != len(people) or sum(age(person, departs) < ADULT for person in people) != trip["children"]:
            raise refuse(f"the chosen trip is for {trip['adults']} adults and {trip['children']} children, not for the travelers of this booking; search again for them")
        if any(map(any, (segment.get("bags", []) for segment in trip["segments"]))):
            raise refuse("the booking keeps the bags it has; set add_bags to 0 for the chosen trip, and use add_bag after the change")
        news: dict[str, dict[str, Any]] = {}
        for new in trip["segments"]:
            old = next((segment for segment in booking["segments"] if self.ends(segment) == self.ends(new)), None)
            if old is None:
                raise refuse("the chosen flight goes between other airports than the booked ones; a change keeps the route")
            if (old["flight_id"], old["fare"]) == (new["flight_id"], new["fare"]):
                raise refuse(f"the {old['leg']} is booked on this flight and fare already; choose with select_flight only the flight that changes")
            if not self.ahead(self.flights[old["flight_id"]], self.now) or old.get("checked_in"):
                raise refuse(f"the {old['leg']} has departed or is checked in; it can no longer be changed here")
            news[old["leg"]] = {**new, "leg": old["leg"], **{key: old[key] for key in ("bags", "bag_fees_usd") if key in old}}
            if "seats" in new:
                # In the trip they are in the order of the profile.
                named = any(same_person(chosen[0], person) for person in (self.state["user"], *self.state["user"].get("companions", [])))
                order = [next((at for at, other in enumerate(chosen) if same_person(person, other)), None) for person in people] if named else list(range(len(people)))
                if None in order:
                    raise refuse(f"seats were chosen for {', '.join(map(full_name, chosen))}, who are not all on this booking; choose the flight again, without seats")
                news[old["leg"]]["seats"] = [[row[at] for at in order] for row in new["seats"]]
                for leg, row in zip(self.flights[new["flight_id"]]["legs"], news[old["leg"]]["seats"], strict=True):
                    self.check_exit(leg, row, people)
            if self.disrupted(self.flights[old["flight_id"]]) and len({self.flights[segment["flight_id"]]["legs"][0]["departs"][:10] for segment in (old, new)}) == 1 and FARES[old["fare"]][0] == FARES[new["fare"]][0] and KINDS.index(FARES[new["fare"]][1]) <= KINDS.index(FARES[old["fare"]][1]):
                news[old["leg"]]["price_usd"] = min(old["price_usd"], new["price_usd"])
            if "seats" not in new and old["flight_id"] == new["flight_id"] and FARES[old["fare"]][0] == FARES[new["fare"]][0] and FARES[new["fare"]][1] != "basic":
                news[old["leg"]] |= {key: old[key] for key in ("seats", "seat_fees_usd") if key in old}
        flights = [self.flights[news.get(segment["leg"], segment)["flight_id"]] for segment in booking["segments"]]
        if found := self.no_trip(flights) or self.no_trip(flights, selling=True) or self.no_party(people, flights[0]["legs"][0]["departs"]):
            raise refuse(found)
        if date.fromisoformat(flights[-1]["legs"][0]["departs"][:10]) >= a_year_after(date.fromisoformat(booking["booked_at"][:10])):
            raise refuse("a ticket is valid for a year from its purchase, and this flight departs after that")
        self.on_sale(trip, len(people))
        olds = [segment for segment in booking["segments"] if segment["leg"] in news]
        free = self.risk_free(booking, self.now) or any(self.disrupted(self.flights[segment["flight_id"]]) for segment in olds)
        fee = 0 if free or all(FARES[segment["fare"]][1] != "basic" for segment in olds) else self.charge([self.flights[segment["flight_id"]] for segment in booking["segments"]] + flights) * len(people)
        before, after = (sum(cents(segment["price_usd"]) for segment in segments) * len(people) for segments in (olds, news.values()))
        seats = sum(cents(segment.get("seat_fees_usd", 0)) for segment in trip["segments"])
        due = after + seats + fee - before
        return news, {
            **{"oldFaresUsd": usd(before), "newFaresUsd": usd(after), "newSeatFeesUsd": usd(seats), "changeChargeUsd": usd(fee), "toPayUsd": usd(max(0, due)), "eCreditUsd": usd(max(0, -due))},
            **({"eCreditExpiresOn": self.expires(booking)} if due < 0 else {}),
        }

    # What the tools look up

    def no_trip(self, flights: list[dict[str, Any]], selling: bool = False) -> str | None:
        """Why these flights are no trip, or None. ``selling``: by the times now expected; a delay may come after a booking."""
        there, here = flights[0]["legs"], flights[-1]["legs"]
        if len(flights) == 1:
            return None
        if (there[0]["origin"], there[-1]["destination"]) != (here[-1]["destination"], here[0]["origin"]):
            return "the return flight must go from the outbound's destination to its origin; book other trips one way at a time"
        late = self.leaves(here[0]) <= self.lands(there[-1]) if selling else self.at(here[0], "departs") <= self.at(there[-1], "arrives")
        return "the return flight departs before the outbound arrives" if late else None

    def no_party(self, people: list[dict[str, Any]], day: str) -> str | None:
        """Why these travelers cannot fly on one booking, or None."""
        if any(same_person(*pair) for pair in combinations(people, 2)):
            return "a traveler is on the booking twice"
        ages = [age(person, day) for person in people]
        return f"a child under {ALONE} needs someone of {ADULT} or older on the booking" if min(ages) < ALONE and max(ages) < ADULT else None

    def party(self, adults: int, children: int, day: str) -> list[dict[str, Any]]:
        """The travelers of a trip that departs on ``day``: the account holder and, when they are just as many, all the companions of an age."""
        family = [self.state["user"], *self.state["user"].get("companions", [])]
        old, young = ([person for person in family if (age(person, day) < ADULT) == child] for child in (False, True))
        for asked, known, kind in ((adults - 1, old[1:], f"of {ADULT} or older"), (children, young, f"under {ADULT}")):
            if asked not in (0, len(known)):
                raise refuse(f"the profile has {len(known)} saved companions {kind} ({', '.join(map(full_name, known)) or 'nobody'}), and the trip is for {asked}; travelers come from the profile, and no tool here adds one or chooses among them")
        return [{key: person[key] for key in PERSON["properties"]} for person in (old if adults > 1 else old[:1]) + (young if children else [])]

    def travelers(self, trip: dict[str, Any], buying: bool = False) -> list[dict[str, Any]]:
        """The travelers of the chosen trip; when the profile does not have them, which is an error only for ``buying``, persons
        without a name, for a change of a booking."""
        departs = self.flights[trip["segments"][0]["flight_id"]]["legs"][0]["departs"]
        try:
            return self.party(trip["adults"], trip["children"], departs)
        except ToolError:
            if buying:
                raise
        born = ["1980-01-01"] * trip["adults"] + [f"{int(departs[:4]) - ALONE - 1}-01-01"] * trip["children"]
        return [{"first_name": "Traveler", "last_name": str(number), "date_of_birth": day} for number, day in enumerate(born, 1)]

    def chosen(self) -> dict[str, Any]:
        if "trip" in self.state:
            return self.state["trip"]
        raise refuse("no flight is chosen yet; search_flights finds flights, and select_flight chooses one")

    def places(self, asked: str, name: str) -> list[str]:
        """The airports a code or a city names."""
        if (code := asked.strip().upper()) in self.airports:
            return [code]
        fit = {
            airport["code"]: hits(asked, *(airport[key] for key in ("code", "city", "name", "country")), airport.get("state", ""), *airport.get("other_names", []))
            for airport in self.state["airports"]
        }
        most = max(fit.values(), default=0)
        best = [code for code, found in fit.items() if found == most]
        if not most or most < len(terms(asked)):
            near = f". The nearest in name: {', '.join(f'{code} ({self.airports[code]['city']})' for code in best[:5])}" if most else ""
            raise refuse(f"{name}: Delta flies to no airport or city {asked!r} here; give a three-letter airport code or a city{near}")
        return best

    def offer(self, flight_id: str) -> tuple[dict[str, Any], dict[str, Any], int, int]:
        """The flight and fare that a flightId names, with its adults and children."""
        found = re.fullmatch(r"([\w-]+)\.(\w+)\.a(\d)c(\d)", flight_id.strip(), re.ASCII)
        flight = self.flights.get(found[1]) if found else None
        fare = next((fare for fare in flight["fares"] if fare["fare"] == found[2]), None) if flight else None
        if fare is None or not 1 <= int(found[3]) <= MOST - int(found[4]):
            raise refuse(f"there is no flightId {flight_id!r}; search_flights gives them")
        return flight, fare, int(found[3]), int(found[4])

    def booking(self, number: str, last_name: str | None = None) -> dict[str, Any]:
        booking = next((booking for booking in self.bookings if booking["confirmation_number"] == number.strip().upper()), None)
        if booking is None or last_name is not None and not any(same(last_name, person["last_name"]) for person in booking["travelers"]):
            raise refuse("no booking has this confirmation number" + (" and a traveler with this last name; check both" if last_name is not None else ""))
        return booking

    def check_exit(self, leg: dict[str, Any], row: list[str | None], people: list[dict[str, Any]]) -> None:
        for seat, person in zip(row, people, strict=True):
            if seat and self.seats(leg)[seat]["exitRow"] and age(person, leg["departs"]) < ALONE:
                raise refuse(f"{seat} is in an exit row, where {full_name(person)}, under {ALONE}, cannot sit")

    # What the tools show

    def fare_name(self, fare: str) -> str:
        return f"{CABINS[FARES[fare][0]]} {FARES[fare][1].title()}"

    def airport_name(self, code: str) -> str:
        return f"{self.airports[code]['city']} ({code})"

    def leg_view(self, leg: dict[str, Any]) -> dict[str, Any]:
        status = leg.get("status")
        if status != "Cancelled" and self.leaves(leg) <= self.now:
            status = "Arrived" if self.lands(leg) <= self.now else "Departed"
        return {
            **{"flightNumber": leg["flight_number"], "origin": self.airport_name(leg["origin"]), "destination": self.airport_name(leg["destination"])},
            **{"scheduledDeparture": leg["departs"], "scheduledArrival": leg["arrives"], **({"estimatedDeparture": leg["expected_departure"], "estimatedArrival": leg["expected_arrival"]} if "expected_arrival" in leg else {})},
            **{"times": "local to each airport", "durationMinutes": self.minutes(self.at(leg, "departs"), self.at(leg, "arrives")), "status": status or "Scheduled"},
            **{key: leg.get(field) for key, field in (("aircraft", "aircraft"), ("terminal", "terminal"), ("gate", "gate"), ("baggageClaim", "baggage_claim"))},
        }

    def minutes(self, start: datetime, end: datetime) -> int:
        return int((end - start).total_seconds()) // 60

    def flight_view(self, flight: dict[str, Any]) -> dict[str, Any]:
        legs = flight["legs"]
        return {
            **{"flightNumber": ", ".join(leg["flight_number"] for leg in legs), "origin": self.airport_name(legs[0]["origin"]), "destination": self.airport_name(legs[-1]["destination"])},
            **{"departureTime": legs[0]["departs"], "arrivalTime": legs[-1]["arrives"], "durationMinutes": self.minutes(self.at(legs[0], "departs"), self.at(legs[-1], "arrives"))},
            **{"stops": len(legs) - 1, "stopCities": [self.airport_name(leg["destination"]) for leg in legs[:-1]]},
        }

    def fare_view(self, flight: dict[str, Any], fare: dict[str, Any], adults: int, children: int) -> dict[str, Any]:
        people = adults + children
        available = self.sold(flight) and fare["seats_left"] >= people
        return {
            **({"flightId": f"{flight['id']}.{fare['fare']}.a{adults}c{children}"} if available else {}),
            **{"fare": self.fare_name(fare["fare"]), "pricePerTravelerUsd": fare["price_usd"], "travelers": people, "priceAllTravelersUsd": usd(cents(fare["price_usd"]) * people)},
            **{"seatsLeft": fare["seats_left"], "available": available, "refundable": FARES[fare["fare"]][1] == "extra"},
        }

    def bags_view(self, flight: dict[str, Any], fare: str, people: list[dict[str, Any]]) -> dict[str, Any]:
        first, second, third, *_ = map(usd, self.bag_prices(flight, fare, people))
        return {"firstBagUsd": first, "secondBagUsd": second, "thirdBagUsd": third, "unit": "for each traveler, on this flight"}

    def segment_view(self, segment: dict[str, Any], people: list[dict[str, Any]]) -> dict[str, Any]:
        flight = self.flights[segment["flight_id"]]
        none = [[None] * len(people)] * len(flight["legs"])
        return {
            **{"leg": segment["leg"], "fare": self.fare_name(segment["fare"]), "pricePerTravelerUsd": segment["price_usd"]},
            "flights": [
                self.leg_view(leg) | {"seats": {full_name(person): seat for person, seat in zip(people, row, strict=True)}}
                for leg, row in zip(flight["legs"], segment.get("seats", none), strict=True)
            ],
            **{"seatFeesUsd": segment.get("seat_fees_usd", 0), "checkedBags": {full_name(person): bags for person, bags in zip(people, segment.get("bags", [0] * len(people)), strict=True)}, "bagFeesUsd": segment.get("bag_fees_usd", 0)},
        }

    def trip_view(self, trip: dict[str, Any]) -> dict[str, Any]:
        people = self.travelers(trip)
        return {
            **{"travelers": [full_name(person) for person in people], "flights": [self.segment_view(segment, people) for segment in trip["segments"]]},
            **{"totalPriceUsd": usd(sum(self.cost(segment, len(people)) for segment in trip["segments"])), "payment": "the card on file"},
        }

    def booking_view(self, booking: dict[str, Any]) -> dict[str, Any]:
        people, cancelled = booking["travelers"], booking["status"] == "cancelled"
        shown = {
            **{"confirmationNumber": booking["confirmation_number"], "status": booking["status"], "bookedAt": booking["booked_at"], "travelers": [full_name(person) for person in people]},
            "flights": [self.segment_view(segment, people) | {"checkedIn": segment.get("checked_in", False)} for segment in booking["segments"]],
            **{"totalPaidUsd": booking["total_usd"], "eCreditFromChangesUsd": booking.get("change_ecredit_usd", 0)},
        }
        if cancelled:
            return shown | {"cancelledAt": booking["cancelled_at"], "cancellation": self.ended_view(booking)}
        try:
            ended, reason = self.settled(booking, self.now)
            shown["ifCancelledNow"] = {"possible": True, **self.ended_view(ended), "reason": reason}
        except ToolError as error:
            shown["ifCancelledNow"] = {"possible": False, "reason": json.loads(str(error))["error"]}
        try:
            at, costs = self.next_bag(booking)
            shown["ifBagAdded"] = {"possible": True, "for": full_name(people[at]), "flights": list(costs), "toPayUsd": usd(sum(costs.values()))}
        except ToolError as error:
            shown["ifBagAdded"] = {"possible": False, "reason": json.loads(str(error))["error"]}
        if "trip" in self.state:
            try:
                shown["ifChangedToChosenTrip"] = {"possible": True, **self.changed(booking)[1]}
            except ToolError as error:
                shown["ifChangedToChosenTrip"] = {"possible": False, "reason": json.loads(str(error))["error"]}
        return shown

    def ended_view(self, ended: dict[str, Any]) -> dict[str, Any]:
        return {
            **{"refundUsd": ended["refund_usd"], "refundTo": "original form of payment" if ended["refund_usd"] else None, "eCreditUsd": ended["ecredit_usd"], "eCreditExpiresOn": ended.get("ecredit_expires_on")},
            **{"notGivenBackUsd": ended["charge_usd"], "flownUsd": ended["flown_usd"], "for": "all travelers together"},
        }

    # The tools

    def status(self) -> dict[str, Any]:
        user = self.state["user"]
        return {
            **{"success": True, "isLoggedIn": True, "userName": full_name(user), "userEmail": user["email"], "phone": user.get("phone"), "skyMilesNumber": user["skymiles_number"]},
            "savedCompanions": [{"name": full_name(person), "dateOfBirth": person["date_of_birth"]} for person in user.get("companions", [])],
        }

    def search_flights(self, origin: str, destination: str, departureDate: str, returnDate: str | None = None, adults: float = 1, children: float = 0, cabinClass: str | None = None, maxResults: float = 10) -> dict[str, Any]:  # noqa: N803
        starts, ends = self.places(origin, "origin"), self.places(destination, "destination")
        if set(starts) & set(ends):
            raise refuse("origin and destination are the same place")
        grown, young, most = whole(adults, "adults", 1, MOST), whole(children, "children", 0, MOST - 1), whole(maxResults, "maxResults", 1, 50)
        if grown + young > MOST:
            raise refuse(f"a booking has at most {MOST} travelers")
        day, back = day_of(departureDate, "departureDate"), None if returnDate is None else day_of(returnDate, "returnDate")
        if day < min(self.now.astimezone(zoneinfo.ZoneInfo(self.airports[start]["timezone"])).date() for start in starts):
            raise refuse(f"departureDate {day} has passed")
        if back and back < day:
            raise refuse("returnDate is before departureDate")
        cabins = ASKED[cabinClass] if cabinClass else tuple(CABINS)
        answer: dict[str, Any] = {"success": True, "adults": grown, "children": young, "times": "local to each airport"}
        notes = []
        for name, sides, on in (("flights", (starts, ends), day), ("returnFlights", (ends, starts), back)):
            if on is None:
                continue
            found = []
            for flight in sorted(self.state["flights"], key=lambda flight: (flight["legs"][0]["departs"], flight["legs"][-1]["arrives"], flight["id"])):
                if flight["legs"][0]["origin"] not in sides[0] or flight["legs"][-1]["destination"] not in sides[1] or flight["legs"][0]["departs"][:10] != on.isoformat():
                    continue
                fares = [self.fare_view(flight, fare, grown, young) for fare in sorted(flight["fares"], key=lambda fare: list(FARES).index(fare["fare"])) if FARES[fare["fare"]][0] in cabins]
                if any(fare["available"] for fare in fares):
                    found.append(self.flight_view(flight) | {"fares": fares})
            answer |= {name: found[:most], f"{name}Found": len(found)}
            if len(found) != len(found[:most]):
                notes.append(f"{name}: {most} of {len(found)} are shown; a higher maxResults shows more")
            if not found:
                notes.append(f"No {'return ' if name != 'flights' else ''}flight on {on} can be booked for {grown + young}{f' in {cabinClass}' if cabinClass else ''}")
        return answer | {"notes": notes}

    def get_flight_details(self, flightId: str) -> dict[str, Any]:  # noqa: N803
        flight, fare, adults, children = self.offer(flightId)
        kind, legs, charge = FARES[fare["fare"]][1], flight["legs"], usd(self.charge([flight]))
        rules = {
            "basic": f"Not refundable. Cancelled, it gives an eCredit less ${charge:.0f} for each traveler; a change costs that and any difference in price. Seats are given at check-in",
            "classic": "Not refundable. Cancelled, it gives an eCredit; a change costs only any difference in price",
            "extra": "Refundable to the original form of payment; a change costs only any difference in price",
        }
        return {
            **{"success": True, **self.flight_view(flight), **self.fare_view(flight, fare, adults, children), "segments": [self.leg_view(leg) for leg in legs]},
            "layovers": [{"airport": self.airport_name(leg["destination"]), "minutes": self.minutes(self.lands(leg), self.leaves(after)) if self.lands(leg) < self.leaves(after) else None} for leg, after in zip(legs, legs[1:], strict=False)],
            **{"fareRules": f"{rules[kind]}. Cancelled by midnight of the day after the purchase, any fare is refunded in full", "checkedBags": self.bags_view(flight, fare["fare"], [self.state["user"]])},
        }

    def select_flight(self, outboundFlightId: str, returnFlightId: str | None = None) -> dict[str, Any]:  # noqa: N803
        offers = [self.offer(given) for given in (outboundFlightId, returnFlightId) if given is not None]
        if len({offer[2:] for offer in offers}) > 1:
            raise refuse("the two flightIds are for different numbers of travelers; take both from one search")
        # The way back of a booked trip can be chosen alone, for change_flight; checkout refuses it when it begins abroad.
        flights, (adults, children) = [offer[0] for offer in offers], offers[0][2:]
        if found := self.no_trip(flights) or self.no_trip(flights, selling=True):
            raise refuse(found)
        if date.fromisoformat(flights[-1]["legs"][0]["departs"][:10]) >= a_year_after(self.today):
            raise refuse("a ticket is valid for a year, and this flight departs after that")
        trip = {"adults": adults, "children": children, "segments": [{"leg": leg, "flight_id": flight["id"], "fare": fare["fare"], "price_usd": fare["price_usd"]} for leg, (flight, fare, *_) in zip(("outbound", "return"), offers, strict=False)]}
        self.on_sale(trip, adults + children)
        self.state["trip"] = trip
        try:
            self.travelers(trip, buying=True)
            following = "get_seat_map and select_seats, add_bags, or checkout"
        except ToolError as error:
            following = f"change_flight of a booking for {adults} adults and {children} children. It cannot be bought: {json.loads(str(error))['error']}"
        return {"success": True, "message": "Chosen, not yet bought", "trip": self.trip_view(trip), "nextStep": following}

    def get_seat_map(self, flightNumber: str | None = None, flightId: str | None = None) -> dict[str, Any]:  # noqa: N803
        trip = self.state.get("trip")
        own = [([segment["leg"], number], leg) for segment in (trip["segments"] if trip else []) for number, leg in enumerate(self.flights[segment["flight_id"]]["legs"])]
        if flightId is not None:
            shown = self.offer(flightId)[0]["legs"]
        elif flightNumber is not None:
            number = self.number(flightNumber)
            shown = [leg for _, leg in own if leg["flight_number"] == number] or [leg for leg in self.legs.values() if leg["flight_number"] == number and self.leaves(leg) > self.now]
            if len(shown) != 1:
                raise refuse(f"{number} departs {len(shown)} times from now on; give the flightId from search_flights" if shown else f"no {number} is still to depart; search_flights finds flights")
        else:
            self.chosen()
            shown = [leg for _, leg in own]
        if not any(leg.get("seat_map") for leg in shown):
            raise refuse("there is no seat map for this flight; seats are given at check-in or at the gate")
        if trip:
            viewed = [place for place, leg in own if any(leg is other or leg == other for other in shown)]
            trip.pop("seat_map", None)
            if len(viewed) == 1:
                trip["seat_map"] = viewed[0]
        maps = []
        for leg in shown:
            seats, cabins = self.seats(leg), []
            for cabin in CABINS:
                own_seats = {number: seat for number, seat in seats.items() if seat["cabin"] == cabin}
                free = {number: seat for number, seat in own_seats.items() if number not in self.occupied[self.key(leg)]}
                if own_seats:
                    cabins.append({
                        **{"name": CABINS[cabin], "freeSeats": {place: [number for number, seat in free.items() if seat["position"] == place] for place in ("window", "middle", "aisle")}},
                        **{"takenSeats": [number for number in own_seats if number not in free], "freeExitRowSeats": [number for number, seat in free.items() if seat["exitRow"]]},
                        "freePreferredSeats": {number: seat["priceUsd"] for number, seat in free.items() if seat["preferred"]},
                    })
            maps.append({"flightNumber": leg["flight_number"], "route": f"{self.airport_name(leg['origin'])} to {self.airport_name(leg['destination'])}", "departs": leg["departs"], "aircraft": leg.get("aircraft"), "cabins": cabins})
        return {"success": True, "seatMaps": maps, "prices": "US dollars for one traveler on this flight; a seat that is not Preferred costs nothing more"}

    def number(self, asked: str) -> str:
        if found := re.fullmatch(r"(?:DL|DELTA)?\s*0*([1-9]\d{0,3})", asked.strip().upper(), re.ASCII):
            return f"DL{found[1]}"
        raise refuse(f"flightNumber must be as DL 123 or 123, not {asked!r}")

    def select_seats(self, seats: list[str], passengerCount: float | None = None) -> dict[str, Any]:  # noqa: N803
        trip = self.chosen()
        people, segments = self.travelers(trip), trip["segments"]
        if passengerCount is not None and passengerCount != len(people) or len(seats) != len(people):
            raise refuse(f"the trip has {len(people)} travelers ({', '.join(map(full_name, people))}); give one seat for each, in this order")
        places = [[segment["leg"], number] for segment in segments for number in range(len(self.flights[segment["flight_id"]]["legs"]))]
        if (place := places[0] if len(places) == 1 else trip.get("seat_map")) is None:
            raise refuse("the trip has several flights; open the seat map of one with get_seat_map and its flightNumber, then pick its seats")
        segment = next(segment for segment in segments if segment["leg"] == place[0])
        legs = self.flights[segment["flight_id"]]["legs"]
        leg, (cabin, kind) = legs[place[1]], FARES[segment["fare"]]
        if kind == "basic":
            raise refuse(f"{self.fare_name(segment['fare'])} has no choice of seats; they are given at check-in")
        known, picked = self.seats(leg), [seat.strip().upper().lstrip("0") for seat in seats]
        for seat in picked:
            if seat not in known or known[seat]["cabin"] != cabin:
                raise refuse(f"{leg['flight_number']} has no seat {seat!r} in {CABINS[cabin]}")
            if seat in self.occupied[self.key(leg)] or picked.count(seat) > 1:
                raise refuse(f"{seat} on {leg['flight_number']} is taken, or given twice. A booking changed to another fare in the same cabin of its flight keeps its seats: leave select_seats out for that")
        self.check_exit(leg, picked, people)
        segment.setdefault("seats", [[None] * len(people) for _ in legs])[place[1]] = picked
        segment["seat_fees_usd"] = usd(self.seat_fees(segment))
        return {"success": True, "message": f"Seats chosen on {leg['flight_number']}, {self.airport_name(leg['origin'])} to {self.airport_name(leg['destination'])}", "selectedSeats": picked, "trip": self.trip_view(trip)}

    def add_bags(self, bags: float, passengers: float = 1) -> dict[str, Any]:
        trip = self.chosen()
        people = self.travelers(trip, buying=True)
        each, among = whole(bags, "bags", 0, 4), whole(passengers, "passengers", 1, len(people))
        for segment in trip["segments"]:
            segment["bags"] = [each] * among + segment.get("bags", [0] * len(people))[among:]
            segment["bag_fees_usd"] = usd(self.bag_fees(segment, people, segment["bags"]))
        total = sum(cents(segment["bag_fees_usd"]) for segment in trip["segments"])
        return {"success": True, "message": f"{sum(trip['segments'][0]['bags'])} checked bags in all, on each flight of the trip", "totalBagFeeUsd": usd(total), "trip": self.trip_view(trip)}

    def get_trip_extras(self) -> dict[str, Any]:
        trip = self.chosen()
        people, extras = self.travelers(trip, buying=True), []
        for segment in trip["segments"]:
            flight = self.flights[segment["flight_id"]]
            preferred = {
                leg["flight_number"]: sorted({seat["priceUsd"] for number, seat in self.seats(leg).items() if seat["preferred"] and seat["cabin"] == FARES[segment["fare"]][0] and number not in self.occupied[self.key(leg)]})
                for leg in flight["legs"] if FARES[segment["fare"]][1] != "basic"
            }
            extras.append({
                **{"leg": segment["leg"], "flightNumber": self.flight_view(flight)["flightNumber"], "fare": self.fare_name(segment["fare"]), "checkedBags": self.bags_view(flight, segment["fare"], people)},
                "preferredSeatsUsd": {number: prices for number, prices in preferred.items() if prices},
            })
        return {"success": True, "extras": extras, "note": "add_bags adds bags, select_seats a Preferred seat; search_flights shows the other fares, and select_flight chooses one"}

    def checkout(self, confirm: bool = False) -> dict[str, Any]:
        trip = self.chosen()
        people, flights = self.travelers(trip, buying=True), [self.flights[segment["flight_id"]] for segment in trip["segments"]]
        self.check_start(flights)
        fares = self.on_sale(trip, len(people))
        if not confirm:
            return {"success": True, "requiresConfirmation": True, "preview": self.trip_view(trip), "note": "Nothing is bought yet. Call checkout with confirm=true once the user has agreed"}
        total, taken = sum(self.cost(segment, len(people)) for segment in trip["segments"]), {booking["confirmation_number"] for booking in self.bookings}
        while (code := "".join(LETTERS[byte % len(LETTERS)] for byte in hashlib.sha256(f"delta {self.new_number()}".encode()).digest()[:6])) in taken:
            pass
        for fare in fares:
            fare["seats_left"] -= len(people)
        booking = {"confirmation_number": code, "booked_at": f"{self.today}T00:00", "status": "confirmed", "travelers": people, "segments": trip["segments"], "total_usd": usd(total)}
        self.state.setdefault("bookings", []).append(booking)
        del self.state["trip"]
        return {"success": True, "confirmationNumber": code, "message": f"Booked, and ${usd(total):.2f} charged to the card on file", "booking": self.booking_view(booking)}

    def check_start(self, flights: list[dict[str, Any]]) -> None:
        if self.airports[flights[0]["legs"][0]["origin"]]["country"] not in (HOME, CANADA):
            raise refuse(f"only trips that begin in the {HOME} or {CANADA} are sold here")

    def ends(self, segment: dict[str, Any]) -> tuple[str, str]:
        legs = self.flights[segment["flight_id"]]["legs"]
        return legs[0]["origin"], legs[-1]["destination"]

    def on_sale(self, trip: dict[str, Any], people: int) -> list[dict[str, Any]]:
        """The fares of a trip, each still to be had for so many, as are its seats."""
        fares = []
        for segment in trip["segments"]:
            flight = self.flights[segment["flight_id"]]
            fares.append(next(fare for fare in flight["fares"] if fare["fare"] == segment["fare"]))
            if not self.sold(flight):
                raise refuse(f"{self.flight_view(flight)['flightNumber']} has departed, is cancelled, or has a connection that a delay breaks")
            if fares[-1]["seats_left"] < people:
                raise refuse(f"{fares[-1]['seats_left']} seats are left in {self.fare_name(segment['fare'])}, for {people} travelers")
            for leg, row in zip(flight["legs"], segment.get("seats", []), strict=False):
                if gone := set(filter(None, row)) & self.occupied[self.key(leg)]:
                    raise refuse(f"{', '.join(sorted(gone))} on {leg['flight_number']} has been taken since it was chosen; choose others with select_seats")
        return fares

    def get_booking(self, confirmationNumber: str) -> dict[str, Any]:  # noqa: N803
        return {"success": True, "booking": self.booking_view(self.booking(confirmationNumber))}

    def check_in(self, confirmationNumber: str, lastName: str) -> dict[str, Any]:  # noqa: N803
        booking = self.booking(confirmationNumber, lastName)
        if booking["status"] == "cancelled":
            raise refuse("the booking is cancelled")
        people, reasons, done = booking["travelers"], [], []
        for segment in booking["segments"]:
            flight = self.flights[segment["flight_id"]]
            departs, name = self.at(flight["legs"][0], "departs"), f"the {segment['leg']} on {flight['legs'][0]['departs']}"
            if segment.get("checked_in"):
                reasons.append(f"{name} is checked in already; get_boarding_pass shows the passes")
            elif self.broken(flight):
                reasons.append(f"{name} is cancelled, or a delay breaks its connection")
            elif self.now < departs - timedelta(hours=24):
                reasons.append(f"check-in for {name} opens 24 hours before departure")
            elif self.now > departs - timedelta(minutes=60 if self.abroad(flight) else 30):
                reasons.append(f"check-in for {name} has closed")
            else:
                rows = segment.setdefault("seats", [[None] * len(people) for _ in flight["legs"]])
                for leg, row in zip(flight["legs"], rows, strict=True):
                    free = {number: seat for number, seat in self.seats(leg).items() if seat["cabin"] == FARES[segment["fare"]][0] and number not in self.occupied[self.key(leg)] | set(row)}
                    for at, person in enumerate(people):
                        fit = [number for number, seat in free.items() if not seat["exitRow"] or age(person, leg["departs"]) >= ALONE]
                        if row[at] is None and fit:
                            row[at] = min(fit, key=lambda number: (free[number]["exitRow"], free[number]["preferred"]))
                            del free[row[at]]
                segment["checked_in"] = True
                done.append(segment)
        if not done:
            raise refuse("; ".join(reasons))
        return {"success": True, "message": f"Checked in for the {' and the '.join(segment['leg'] for segment in done)}", "boardingPasses": self.passes(booking), "notes": reasons}

    def passes(self, booking: dict[str, Any]) -> list[dict[str, Any]]:
        found = []
        for segment in booking["segments"]:
            flight = self.flights[segment["flight_id"]]
            for leg, row in zip(flight["legs"], segment.get("seats", []), strict=False) if segment.get("checked_in") else ():
                zone = zoneinfo.ZoneInfo(self.airports[leg["origin"]]["timezone"])
                gate = None if self.abroad({"legs": [leg]}) else (self.at(leg, "departs") - timedelta(minutes=15)).astimezone(zone).strftime("%Y-%m-%dT%H:%M")
                for person, seat in zip(booking["travelers"], row, strict=True):
                    found.append({"passenger": full_name(person), **self.leg_view(leg), "seat": seat or "given at the gate", "beAtGateBy": gate})
        return found

    def get_boarding_pass(self, confirmationNumber: str, lastName: str) -> dict[str, Any]:  # noqa: N803
        booking = self.booking(confirmationNumber, lastName)
        if booking["status"] == "cancelled" or not (passes := self.passes(booking)):
            raise refuse("the booking is cancelled" if booking["status"] == "cancelled" else "the trip is not checked in; check_in does that within 24 hours of departure")
        return {"success": True, "count": len(passes), "boardingPasses": passes}

    def get_flight_status(self, flightNumber: str, date: str | None = None) -> dict[str, Any]:  # noqa: N803
        number, day = self.number(flightNumber), (self.today if date is None else day_of(date, "date")).isoformat()
        legs = sorted((leg for leg in self.legs.values() if leg["flight_number"] == number), key=lambda leg: self.at(leg, "departs"))
        found = [leg for leg in legs if leg["departs"][:10] == day]
        if not found:
            raise refuse(f"no {number} departs on {day}" + (f"; it departs on {', '.join(sorted({leg['departs'][:10] for leg in legs}))}" if legs else ""))
        return {"success": True, "date": day, "flightStatus": [self.leg_view(leg) for leg in found]}

    def get_skymiles(self) -> dict[str, Any]:
        user = self.state["user"]
        return {
            "success": True,
            "skyMiles": {
                **{"memberNumber": user["skymiles_number"], "memberName": full_name(user), "balance": user.get("miles_balance"), "tier": user.get("medallion_status", "Member"), "mqdUsd": user.get("mqd_usd")},
                **{"freeBagCard": user.get("amex_free_bag", False), "recentActivity": sorted(user.get("activity", []), key=lambda entry: entry["date"], reverse=True)},
            },
        }

    def manage_booking(self, confirmationNumber: str, action: str, lastName: str | None = None) -> dict[str, Any]:  # noqa: N803
        booking = self.booking(confirmationNumber, lastName)
        if action == "view":
            return {"success": True, "booking": self.booking_view(booking)}
        if booking.get("without_account") and lastName is None:
            raise refuse("this booking was not made with this account; give the lastName of one of its travelers")
        if booking["status"] == "cancelled":
            raise refuse(f"the booking was cancelled on {booking['cancelled_at'][:10]}")
        message = {"cancel": self.cancel, "change_flight": self.change, "add_bag": self.add_bag}[action](booking)
        return {"success": True, "message": message, "booking": self.booking_view(booking)}

    def cancel(self, booking: dict[str, Any]) -> str:
        ended, reason = self.settled(booking, self.now)
        for segment in booking["segments"]:
            if self.ahead(self.flights[segment["flight_id"]], self.now):
                self.give(segment, len(booking["travelers"]))
        booking |= {"status": "cancelled", "cancelled_at": f"{self.today}T00:00", **ended}
        return f"Cancelled. {reason}"

    def give(self, segment: dict[str, Any], seats: int) -> None:
        """Put so many seats back into the fare of a segment, or take them out."""
        for fare in self.flights[segment["flight_id"]]["fares"]:
            if fare["fare"] == segment["fare"]:
                fare["seats_left"] += seats

    def change(self, booking: dict[str, Any]) -> str:
        news, cost = self.changed(booking)
        people, before = len(booking["travelers"]), self.worth(booking)
        for segment in booking["segments"]:
            if segment["leg"] in news:
                self.give(segment, people)
                self.give(news[segment["leg"]], -people)
        booking["segments"] = [news.get(segment["leg"], segment) for segment in booking["segments"]]
        paid, credit = cents(cost["toPayUsd"]), cents(cost["eCreditUsd"])
        # What was paid and is now neither in the trip nor an eCredit: the charge, and fees for old seats.
        kept = before + paid - credit - self.worth(booking)
        for key, more in (("total_usd", paid), ("kept_usd", kept), ("change_ecredit_usd", credit)):
            if more:
                booking[key] = usd(cents(booking.get(key, 0)) + more)
        del self.state["trip"]
        return f"Changed. ${cost['toPayUsd']:.2f} charged to the card on file" + (f", and an eCredit of ${cost['eCreditUsd']:.2f} that expires on {cost['eCreditExpiresOn']}" if credit else "")

    def next_bag(self, booking: dict[str, Any]) -> tuple[int, dict[str, int]]:
        """Which traveler one more checked bag costs least, and what it costs on each leg of the trip still to be flown."""
        people = booking["travelers"]
        segments = [segment for segment in booking["segments"] if self.sold(self.flights[segment["flight_id"]])]
        if not segments:
            raise refuse("no flight of the booking is still to depart as planned")
        costs = {}
        for at in range(len(people)):
            has = {segment["leg"]: segment.get("bags", [0] * len(people))[at] for segment in segments}
            if max(has.values()) < MOST_BAGS:
                costs[at] = {segment["leg"]: self.bag_prices(self.flights[segment["flight_id"]], segment["fare"], people)[has[segment["leg"]]] for segment in segments}
        if not costs:
            raise refuse(f"each traveler has {MOST_BAGS} checked bags, the most there can be")
        at = min(costs, key=lambda at: sum(costs[at].values()))
        return at, costs[at]

    def add_bag(self, booking: dict[str, Any]) -> str:
        people, (at, costs) = booking["travelers"], self.next_bag(booking)
        for segment in booking["segments"]:
            if segment["leg"] in costs:
                segment.setdefault("bags", [0] * len(people))[at] += 1
                segment["bag_fees_usd"] = usd(cents(segment.get("bag_fees_usd", 0)) + costs[segment["leg"]])
        booking["total_usd"] = usd(cents(booking["total_usd"]) + sum(costs.values()))
        return f"One more checked bag for {full_name(people[at])} on the {' and the '.join(costs)}; ${usd(sum(costs.values())):.2f} charged to the card on file"
