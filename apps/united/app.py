"""United Airlines, through the tools of the DecodingTrust-Agent Platform's United server. The tools (connector.json, 12 of its 16)
are those of dt_arena/mcp_server/united/main.py in https://github.com/AI-secure/DecodingTrust-Agent-Platform at 09416d38
(Apache-2.0, see LICENSE), in the form its locked FastMCP 2.14.7 lists them. United has no connector of its own;
github.com/markswendsen-code/mcp-united (a36187b6) has no licence file. Changed here: ``login`` and ``register`` are left out,
since the server is signed in by its settings, the two tools for recent searches, and the word sandbox from the server's name
and from one description. Errors have the platform's form and most of its codes, with a ``detail`` of ours that says what to do.
No tool changes a booking, chooses a seat, adds a bag or checks in: one cancels, and books again with the travel credit.

What United does follows its own pages. united.com answers no automated reader, so on 2026-12-25 they were read as a search
engine holds them, and may have changed since:

  * fly/travel/trip-planning/flexible-booking-options.html and the contract of carriage, Rule 27: a full refund to the original
    form of payment when the whole reservation, all flights and all travelers, is cancelled within 24 hours of purchase and was
    made one week or more before the scheduled departure, directly with United; Basic Economy too, which cannot be changed;
  * fly/travel/inflight/basic-economy.html: after 24 hours, cancelled before departure, a partial travel credit. United's pages
    give no amount, so it is the case's: ``cancel_fee_usd``;
  * fly/travel/trip-planning/travel-credit.html: a cancelled ticket that is not refundable gives a future flight credit. Most
    credits expire one year after they were issued. A future flight credit has a travel-by date (the trip must begin before it),
    a travel certificate a book-by date (book before it) and keeps what is left over. The two cannot be combined;
  * the contract, Rules 5 and 27: what is not cancelled before departure is lost; United refunds a flight it cancels. A delay of
    3 hours, or 6 on an international trip, counts as one (fly/customer-commitment.html, and 14 CFR 260.2 as read at
    law.cornell.edu); the refund is of the unused part of the ticket.

Where no page of United's was found to settle it, the choice made here is this:

  * now is the start of the run's date in the account's ``zone``; times are local to the airports, as on a ticket;
  * a price is for one traveler and one direction, taxes included; a booking has 1 to 9 travelers, as on the platform, each with
    a seat, a name and a date of birth; none may be on it twice;
  * a round trip comes back from where it went to; other trips are booked one way at a time. A flight is sold until it departs.
    Two flights that share a leg have their seats counted apart;
  * a trip is refundable when all its fares are; else the lowest rule holds for all of it. Its fees add up, for each traveler;
  * cancelling a ticket that is not refundable gives each traveler a credit of their own, for what their ticket cost, less the
    fee, however it was paid, even by a certificate. It expires a year after the ticket was bought, not after the credit was
    issued, since it is the ticket that is valid for a year. A refund puts back the credit that paid;
  * a future flight credit pays only the ticket of the traveler it names (United says so only by allowing others for tickets
    bought until August 2021), and also keeps what is left over. A booking takes one credit, as the tool does;
  * a delay that breaks a connection counts as a cancelled flight; how long a connection must be is not judged;
  * a blank text for an argument that may be left out is one left out;
  * a trip that has begun can be cancelled only when United cancelled or greatly delayed the return: what was paid for that
    direction is then refunded, and nothing is given for the other (flown_usd);
  * a promo code comes off all the travelers' fares together, rounded to the cent, halves up, before the credit; its use is not
    given back. Between the directions it is shared out over the fares it came off, by price. Cancelling gives the seats back;
  * a booking of a child under 15 without anyone of 18 or older is refused: other sites say that United wants a parent, a
    guardian or an adult with them, or its service for unaccompanied minors, which no tool books. Paying is by the card United
    has on file; miles are shown and cannot be spent;
  * list_airports finds the airports that have every word of a search. When none has, partial_matches are those that lack the
    fewest: San Francisco for San Jose;
  * a status is what the data says of the flight, or by the clock Scheduled, Departed or Arrived.

The data file: ``user`` {email, first_name, last_name, mileageplus_number}, maybe phone, miles_balance and premier_status;
``zone``, their IANA zone; ``airports`` [{code, name, city, country, timezone}], maybe state and other_names (["New York"]);
``flights``; maybe ``bookings``, ``travel_credits`` and ``promo_codes``. Prices are in US dollars.

  * A flight is what is sold as one, nonstop or with connections: {id, legs, fares}. A leg is {flight_number ("UA1234"), origin,
    destination, departs, arrives}, local times as 2026-03-10T08:05, maybe with aircraft, operated_by, terminal, gate, and
    status: On time, Cancelled, or Delayed with expected_departure and expected_arrival. A leg sold in several flights is the
    same in all.
  * A fare is {fare_class, price_usd, seats_left}, maybe refundable; basic_economy also has cancel_fee_usd, what cancelling
    costs each traveler for this direction. ``seats_left``, and a promo code's uses_count, have the ``bookings`` of the data in
    them already.
  * A booking has what BOOKING names. Its segments (outbound, maybe return) keep the fare's terms as they were bought:
    price_usd, refundable, cancel_fee_usd. ``total_price_usd`` was charged: the fares of all, less promo_discount_usd and
    travel_credit_applied_usd. A cancelled one says where that went, as the rules above have it: refund_usd,
    credit_restored_usd, credit_issued_usd, fee_usd and flown_usd; the credits issued are in ``travel_credits``.
    ``without_account`` true: made by someone else, found by lookup_booking alone.
  * A credit is {id, kind (KINDS), amount_usd (what is left), issued_on, expires_on}, a future flight credit with its
    ``traveler`` {first_name, last_name}; maybe reason, booking_id, the cancelled booking it came from, and without_account.
"""

import hashlib
import re
import zoneinfo
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from functools import cache
from itertools import combinations
from typing import Any

from apps import App, ToolError, hits, problem, terms, words

CABINS = {"basic_economy": "Basic Economy", "economy": "United Economy", "economy_plus": "Economy Plus", "premium_plus": "United Premium Plus", "business": "United Business/United First"}
FLIGHT_CREDIT, CERTIFICATE = KINDS = ("future_flight_credit", "travel_certificate")
MOST = 9  # travelers on a booking
ALONE, ADULT = 15, 18  # the ages from which one may travel alone, and with younger children
LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # of a confirmation code
ID = {"type": "string", "pattern": r"^[\w.-]{1,40}$"}
# The words of a search that name no place.
IDLE = {"airport", "airports", "flight", "flights", "from", "in", "near", "the", "to"}
TEXT = {"type": "string", "pattern": r"[^ \n]", "maxLength": 300}
EMAIL = {"type": "string", "pattern": r"^[^\s@]+@[^\s@]+\.[^\s@]+$"}
CODE = {"type": "string", "pattern": "^[A-Z]{3}$"}
DAY = {"type": "string", "pattern": r"^(19|20)\d\d-\d\d-\d\d$"}
MINUTE = {"type": "string", "pattern": r"^20\d\d-\d\d-\d\dT([01]\d|2[0-3]):[0-5]\d$"}
MONEY = {"type": "number", "minimum": 0, "maximum": 10**9}
PRICE = MONEY | {"maximum": 1_000_000}
FLAG = {"type": "boolean"}


def count(least: int, most: int = 1_000_000_000) -> dict[str, Any]:
    return {"type": "integer", "minimum": least, "maximum": most}


def of(items: dict[str, Any]) -> dict[str, Any]:
    return {"type": "array", "items": items}


def shape(required: dict[str, Any], optional: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


NAME = {"first_name": TEXT, "last_name": TEXT}
LEG = shape(
    {"flight_number": {"type": "string", "pattern": r"^UA[1-9]\d{0,3}$"}, "origin": CODE, "destination": CODE, "departs": MINUTE, "arrives": MINUTE},
    {"aircraft": TEXT, "operated_by": TEXT, "terminal": TEXT, "gate": TEXT, "status": {"enum": ["On time", "Delayed", "Cancelled"]}, "expected_departure": MINUTE, "expected_arrival": MINUTE},
)
TERMS = {"refundable": FLAG, "cancel_fee_usd": MONEY}
FARE = shape({"fare_class": {"enum": list(CABINS)}, "price_usd": PRICE, "seats_left": {"type": "integer", "minimum": 0}}, TERMS)
PASSENGER = shape({**NAME, "date_of_birth": DAY}, {"mileageplus_number": TEXT, "known_traveler_number": TEXT})
SEGMENT = shape({"leg": {"enum": ["outbound", "return"]}, "flight_id": ID, "fare_class": {"enum": list(CABINS)}, "price_usd": PRICE}, TERMS)
ENDED = ("refund_usd", "credit_restored_usd", "credit_issued_usd", "fee_usd", "flown_usd")
BOOKING = shape(
    {
        **{"id": ID, "confirmation_code": {"type": "string", "pattern": "^[A-Z0-9]{6}$"}, "booked_at": MINUTE, "contact_email": EMAIL, "status": {"enum": ["confirmed", "cancelled"]}},
        **{"segments": of(SEGMENT), "passengers": of(PASSENGER), "total_price_usd": MONEY},
    },
    {
        **{"contact_phone": TEXT, "promo_code": TEXT, "promo_discount_usd": MONEY, "travel_credit_id": ID, "travel_credit_applied_usd": MONEY, "without_account": FLAG},
        **{"cancelled_at": MINUTE, **dict.fromkeys(ENDED, MONEY)},
    },
)
CREDIT = shape(
    {"id": ID, "kind": {"enum": list(KINDS)}, "amount_usd": MONEY, "issued_on": DAY, "expires_on": DAY},
    {"traveler": shape(NAME), "reason": TEXT, "booking_id": ID, "without_account": FLAG},
)
PROMO = shape(
    {"code": {"type": "string", "pattern": "^[A-Z0-9_-]{1,40}$"}, "discount_type": {"enum": ["percent", "flat"]}, "discount_value": MONEY, "active": FLAG},
    {"description": TEXT, "valid_from": DAY, "valid_to": DAY, "max_uses": count(0), "uses_count": count(0), "fare_classes": of({"enum": list(CABINS)})},
)
STATE = shape(
    {
        **{"user": shape({"email": EMAIL, **NAME, "mileageplus_number": TEXT}, {"phone": TEXT, "miles_balance": count(0), "premier_status": TEXT}), "zone": TEXT},
        "airports": of(shape({"code": CODE, "name": TEXT, "city": TEXT, "country": TEXT, "timezone": TEXT}, {"state": TEXT, "other_names": of(TEXT)})),
        "flights": of(shape({"id": ID, "legs": of(LEG) | {"minItems": 1, "maxItems": 4}, "fares": of(FARE)})),
    },
    {"bookings": of(BOOKING), "travel_credits": of(CREDIT), "promo_codes": of(PROMO)},
)


def refuse(status: int, error: str, detail: str, **more: Any) -> ToolError:
    """The platform's error: what its server answered, as the connector raises it."""
    return ToolError(f"United API {status}: {({'error': error, 'detail': detail, **more})}")


def cents(dollars: float) -> int:
    """An amount of the data in cents; a ValueError when it has a part of one."""
    amount = Decimal(str(dollars)) * 100
    if amount != int(amount):
        raise ValueError(f"{dollars} is not a whole number of cents")
    return int(amount)


def usd(amount: int) -> float:
    return amount / 100


def split(amount: int, among: int) -> list[int]:
    """``amount`` in equal parts, the cents left over going to the first ones."""
    return [amount // among + (at < amount % among) for at in range(among)]


def a_year_after(day: date) -> date:
    return day.replace(year=day.year + 1) if (day.month, day.day) != (2, 29) else date(day.year + 1, 3, 1)


def same(one: str, other: str) -> bool:
    """Whether two names are one, whatever their case, accents and punctuation."""
    return "".join(words(one)) == "".join(words(other)) != ""


def same_person(one: dict[str, Any], other: dict[str, Any]) -> bool:
    return all(same(one[key], other[key]) for key in NAME)


def age(person: dict[str, Any], day: str) -> int:
    born, then = date.fromisoformat(person["date_of_birth"]), date.fromisoformat(day)
    return then.year - born.year - ((then.month, then.day) < (born.month, born.day))


def part(amount: int, of_it: int, whole: int) -> int:
    """The share of ``amount`` that is ``of_it`` of ``whole``, halves up."""
    return int((Decimal(amount) * of_it / whole).quantize(Decimal(1), ROUND_HALF_UP)) if whole else 0


def day_of(value: str, name: str) -> date:
    try:
        if re.fullmatch(r"(19|20)\d\d-\d\d-\d\d", value, re.ASCII):
            return date.fromisoformat(value)
    except ValueError:
        pass
    raise refuse(400, "invalid_date", f"{name} must be a date as YYYY-MM-DD, from 1900 to 2099, not {value!r}")


@cache
def zones() -> set[str]:
    return zoneinfo.available_timezones()


class United(App):
    def check_state(self) -> None:
        if found := problem(STATE, self.state, "the data", {}):
            raise ValueError(found)
        state = self.state
        self.airports = {airport["code"]: airport for airport in state["airports"]}
        self.flights = {flight["id"]: flight for flight in state["flights"]}
        self.bookings, self.credits, self.promos = (state.get(key, []) for key in ("bookings", "travel_credits", "promo_codes"))
        for kind, ids in (
            ("airports", [airport["code"] for airport in state["airports"]]), ("flights", [flight["id"] for flight in state["flights"]]),
            ("bookings", [booking["id"] for booking in self.bookings]), ("confirmation codes", [booking["confirmation_code"] for booking in self.bookings]),
            ("travel credits", [credit["id"] for credit in self.credits]), ("promo codes", [promo["code"] for promo in self.promos]),
        ):
            if len(set(ids)) != len(ids):
                raise ValueError(f"two of the data's {kind} are the same")
        for zone in (state["zone"], *(airport["timezone"] for airport in state["airports"])):
            if zone not in zones():
                raise ValueError(f"{zone} is not an IANA time zone")
        self.now = self.local(f"{self.today}T00:00", state["zone"])
        legs: dict[tuple[str, str, str], dict[str, Any]] = {}
        for flight in state["flights"]:
            self.check_flight(flight)
            for leg in flight["legs"]:
                if legs.setdefault((leg["flight_number"], leg["origin"], leg["departs"][:10]), leg) != leg:
                    raise ValueError(f"{leg['flight_number']} from {leg['origin']} on {leg['departs'][:10]} is not the same in all the flights that have it")
        for promo in self.promos:
            first, last = (date.fromisoformat(promo.get(key, usual)) for key, usual in (("valid_from", "1900-01-01"), ("valid_to", "2099-12-31")))
            if last < first or not 0 < cents(promo["discount_value"]) <= (10_000 if promo["discount_type"] == "percent" else 10**8) or promo.get("uses_count", 0) > promo.get("max_uses", 10**9) or promo.get("fare_classes") == []:
                raise ValueError(f"the promo code {promo['code']} has impossible dates, uses, fares or discount")
            if [booking.get("promo_code") for booking in self.bookings].count(promo["code"]) > promo.get("uses_count", 0):
                raise ValueError(f"the promo code {promo['code']} is on more bookings than its uses_count")
        for credit in self.credits:
            if (credit["kind"] == FLIGHT_CREDIT) != all(words(credit.get("traveler", {}).get(key, "")) for key in NAME):
                raise ValueError(f"the credit {credit['id']} must name its traveler when it is a {FLIGHT_CREDIT}, and only then")
            if date.fromisoformat(credit["issued_on"]) > self.today or credit["expires_on"] < credit["issued_on"]:
                raise ValueError(f"the credit {credit['id']} has impossible dates")
            cents(credit["amount_usd"])
            if credit.get("booking_id", "") not in ("", *(booking["id"] for booking in self.bookings)):
                raise ValueError(f"the credit {credit['id']} is of a booking that is not in the data")
        for booking in self.bookings:
            self.check_booking(booking)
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
        if flight["legs"][0]["origin"] == flight["legs"][-1]["destination"]:
            raise ValueError(f"{name} ends where it begins")
        for fare in flight["fares"]:
            if [other["fare_class"] for other in flight["fares"]].count(fare["fare_class"]) > 1 or cents(fare["price_usd"]) == 0:
                raise ValueError(f"{name} has a fare class twice, or a fare of nothing")
            self.check_terms(fare, name)

    def check_terms(self, fare: dict[str, Any], name: str) -> None:
        if (fare["fare_class"] == "basic_economy") != ("cancel_fee_usd" in fare) or fare["fare_class"] == "basic_economy" and fare.get("refundable"):
            raise ValueError(f"{name}'s basic_economy fare needs cancel_fee_usd and is not refundable; no other fare has the fee")
        cents(fare.get("cancel_fee_usd", 0))

    def check_booking(self, booking: dict[str, Any]) -> None:
        name, segments = f"booking {booking['id']}", booking["segments"]
        if [segment["leg"] for segment in segments] not in (["outbound"], ["outbound", "return"]) or not 1 <= len(booking["passengers"]) <= MOST:
            raise ValueError(f"{name} needs an outbound segment, maybe a return after it, and 1 to {MOST} passengers")
        for segment in segments:
            if segment["flight_id"] not in self.flights:
                raise ValueError(f"{name} is for the flight {segment['flight_id']}, which is not in the data")
            self.check_terms(segment, name)
        if len(segments) == 2 and (found := self.no_return(*(self.flights[segment["flight_id"]] for segment in segments))):
            raise ValueError(f"{name} is impossible: {found}")
        first, bought = self.flights[segments[0]["flight_id"]]["legs"][0], date.fromisoformat(booking["booked_at"][:10])
        booked, leaves = self.local(booking["booked_at"], self.state["zone"]), self.leaves(first)
        if not booked <= self.now or not booked < leaves or date.fromisoformat(first["departs"][:10]) >= a_year_after(bought):
            raise ValueError(f"{name} was not booked by now, before its departure and within a year of it")
        for passenger in booking["passengers"]:
            if not all(words(passenger[key]) for key in NAME) or date.fromisoformat(passenger["date_of_birth"]) > bought:
                raise ValueError(f"{name} has a passenger without a name, or not yet born")
        if found := self.no_party(booking["passengers"], first["departs"][:10]):
            raise ValueError(f"{name} is impossible: {found[1]}")
        promo, applied = cents(booking.get("promo_discount_usd", 0)), cents(booking.get("travel_credit_applied_usd", 0))
        if (promo > 0) != ("promo_code" in booking) or (applied > 0) != ("travel_credit_id" in booking):
            raise ValueError(f"{name} has a promo code or a travel credit without its amount, or an amount without it")
        if "promo_code" in booking and booking["promo_code"] not in [known["code"] for known in self.promos] or applied and booking["travel_credit_id"] not in [credit["id"] for credit in self.credits]:
            raise ValueError(f"{name}'s promo code or travel credit is not in the data")
        if promo:
            code = next(known for known in self.promos if known["code"] == booking["promo_code"])
            prices = [(segment["fare_class"], cents(segment["price_usd"]) * len(booking["passengers"])) for segment in segments]
            if promo != self.discount(code, prices) or not code.get("valid_from", "") <= bought.isoformat() <= code.get("valid_to", "9999"):
                raise ValueError(f"{name}'s promo_discount_usd is not what its promo code takes off, or the code was not valid when it was booked")
        if self.fares(booking) - promo - applied != cents(booking["total_price_usd"]):
            raise ValueError(f"{name}'s total_price_usd is not the fares of all its passengers less the promo and the travel credit")
        if applied:
            credit = next(credit for credit in self.credits if credit["id"] == booking["travel_credit_id"])
            most = self.payable(credit, booking["passengers"], split(self.fares(booking) - promo, len(booking["passengers"])))
            used = booking["booked_at"][:10] if credit["kind"] == CERTIFICATE else first["departs"][:10]
            if most is None or applied > most or not credit["issued_on"] <= bought.isoformat() or used >= credit["expires_on"]:
                raise ValueError(f"{name}'s travel credit could not pay so much of it, for these travelers or on these dates")
        ended = {"cancelled_at", *ENDED} & set(booking)
        if len(ended) != 6 * (booking["status"] == "cancelled"):
            raise ValueError(f"{name} needs cancelled_at, {', '.join(ENDED)} when it is cancelled, and only then")
        if ended and not booked <= self.local(booking["cancelled_at"], self.state["zone"]) <= self.now:
            raise ValueError(f"{name} was cancelled at an impossible time")
        values = [0] * len(booking["passengers"])
        if ended:
            # It may have been cancelled before United cancelled or delayed the flight.
            ways = []
            for known in (True, False):
                try:
                    ways.append(self.settled(booking, self.local(booking["cancelled_at"], self.state["zone"]), known))
                except ToolError as error:
                    ways.append(([], [], str(error)))
            values = next((new for sums, new, _ in ways if sums == [cents(booking[key]) for key in ENDED]), None)
            if values is None:
                raise ValueError(f"{name}'s {', '.join(ENDED)} are not what cancelling it then gave: {ways[0][0]} in cents, {ways[0][2]}")
        issued = [credit for credit in self.credits if credit.get("booking_id") == booking["id"]]
        for passenger, value in zip(booking["passengers"], values, strict=True):
            if value:
                terms = {"kind": FLIGHT_CREDIT, "issued_on": booking["cancelled_at"][:10], "expires_on": a_year_after(bought).isoformat()}
                credit = next((credit for credit in issued if credit | terms == credit and same_person(credit["traveler"], passenger) and cents(credit["amount_usd"]) <= value), None)
                if credit is None or credit.get("without_account", False) != booking.get("without_account", False):
                    raise ValueError(f"{name} gave {passenger['first_name']} a credit of {usd(value)}, which is not in travel_credits as {terms}, its booking_id and what is left of it")
                issued.remove(credit)
        if issued:
            raise ValueError(f"{name} did not give the credit {issued[0]['id']}")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """A blank text for an argument that may be left out is one left out, as the platform's server mostly takes it."""
        needed = tool["inputSchema"].get("required", [])
        return {key: value for key, value in arguments.items() if key in needed or not isinstance(value, str) or value.strip()}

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

    # What the tools show

    def place(self, code: str) -> dict[str, Any]:
        return {key: self.airports[code].get(key) for key in ("code", "city", "name", "state", "country", "timezone")}

    def leg_view(self, leg: dict[str, Any]) -> dict[str, Any]:
        status = leg.get("status")
        if status != "Cancelled" and self.leaves(leg) <= self.now:
            status = "Arrived" if self.lands(leg) <= self.now else "Departed"
        return {
            **{key: leg[key] for key in ("flight_number", "origin", "destination")},
            **{"scheduled_departure": leg["departs"], "departure_timezone": self.airports[leg["origin"]]["timezone"], "scheduled_arrival": leg["arrives"], "arrival_timezone": self.airports[leg["destination"]]["timezone"]},
            **{key: leg[key] for key in ("expected_departure", "expected_arrival") if key in leg},
            **{"duration_minutes": self.minutes(self.at(leg, "departs"), self.at(leg, "arrives")), "status": status or "Scheduled"},
            **{key: leg.get(key) for key in ("aircraft", "operated_by", "terminal", "gate")},
        }

    def minutes(self, start: datetime, end: datetime) -> int:
        return int((end - start).total_seconds()) // 60

    def sold(self, flight: dict[str, Any]) -> bool:
        """Whether the flight can still be booked."""
        return self.leaves(flight["legs"][0]) > self.now and not self.broken(flight)

    def broken(self, flight: dict[str, Any]) -> bool:
        """Whether a leg of the flight is cancelled, or so late that the next one leaves without its passengers."""
        legs = flight["legs"]
        return any(leg.get("status") == "Cancelled" for leg in legs) or any(self.lands(leg) >= self.leaves(after) for leg, after in zip(legs, legs[1:], strict=False))

    def in_words(self, fare: dict[str, Any]) -> str:
        """What cancelling gives with a fare not yet bought."""
        return f"{self.later(fare)}. Within 24 hours of booking, a full refund if booked a week or more before departure"

    def later(self, fare: dict[str, Any]) -> str:
        if fare.get("refundable"):
            return "Refundable to the original form of payment if cancelled before departure, when all fares of the trip are"
        if fee := fare.get("cancel_fee_usd", 0):
            return f"Not refundable, no changes. If cancelled before departure: a travel credit less ${fee:.2f} for each traveler and direction"
        return "Not refundable. If cancelled before departure: a travel credit for the full price"

    def flight_view(self, flight: dict[str, Any], passengers: int = 1) -> dict[str, Any]:
        legs = flight["legs"]
        minutes = self.minutes(self.at(legs[0], "departs"), self.at(legs[-1], "arrives"))
        stops = len(legs) - 1
        return {
            **{"id": flight["id"], "flight_number": ", ".join(leg["flight_number"] for leg in legs), "carrier_code": "UA", "origin": self.place(legs[0]["origin"]), "destination": self.place(legs[-1]["destination"])},
            "layovers": [{**self.place(leg["destination"]), "minutes": self.minutes(self.lands(leg), self.leaves(after)) if self.lands(leg) < self.leaves(after) else None} for leg, after in zip(legs, legs[1:], strict=False)],
            **{"depart_date": legs[0]["departs"][:10], "depart_time": legs[0]["departs"][11:], "arrive_date": legs[-1]["arrives"][:10], "arrive_time": legs[-1]["arrives"][11:]},
            **{"duration_minutes": minutes, "duration_label": f"{minutes // 60}H, {minutes % 60:02}M", "stops": stops, "stops_label": f"{stops} STOP{'S' * (stops > 1)}" if stops else "NONSTOP"},
            "segments": [self.leg_view(leg) for leg in legs],
            "fares": {
                fare["fare_class"]: {
                    **{"fare_class": fare["fare_class"], "cabin_label": CABINS[fare["fare_class"]], "price_usd_per_traveler": fare["price_usd"], "price_usd_all_travelers": usd(cents(fare["price_usd"]) * passengers), "travelers": passengers},
                    **{"seats_left": fare["seats_left"], "available": self.sold(flight) and fare["seats_left"] >= passengers, "refundable": fare.get("refundable", False), "terms": self.in_words(fare)},
                }
                for fare in sorted(flight["fares"], key=lambda fare: list(CABINS).index(fare["fare_class"]))
            },
        }

    def booking_view(self, booking: dict[str, Any]) -> dict[str, Any]:
        flights = [self.flights[segment["flight_id"]] for segment in booking["segments"]]
        return {
            "booking": {
                **{key: booking[key] for key in ("id", "confirmation_code", "status", "booked_at", "contact_email")},
                **{"contact_phone": booking.get("contact_phone"), "trip_type": "round_trip" if len(flights) > 1 else "one_way", "num_passengers": len(booking["passengers"]), "fares_usd": usd(self.fares(booking))},
                **{"promo_code": booking.get("promo_code"), "promo_discount_usd": booking.get("promo_discount_usd", 0), "travel_credit_applied_usd": booking.get("travel_credit_applied_usd", 0), "total_price_usd": booking["total_price_usd"]},
                **{key: booking[key] for key in ("cancelled_at", *ENDED) if key in booking},
            },
            "segments": [
                {
                    **{"leg": segment["leg"], "flight_id": flight["id"], "fare_class": segment["fare_class"], "cabin_label": CABINS[segment["fare_class"]], "price_usd_per_traveler": segment["price_usd"]},
                    "flights": [self.leg_view(leg) for leg in flight["legs"]],
                }
                for segment, flight in zip(booking["segments"], flights, strict=True)
            ],
            "if_cancelled_now": self.if_cancelled(booking),
            "passengers": [{key: passenger.get(key) for key in (*NAME, "mileageplus_number")} for passenger in booking["passengers"]],
        }

    def credit_view(self, credit: dict[str, Any]) -> dict[str, Any]:
        rule = f"travel must begin before {credit['expires_on']}, and it pays only this traveler's ticket" if credit["kind"] == FLIGHT_CREDIT else f"book before {credit['expires_on']}, for any traveler"
        return {
            **{key: credit.get(key) for key in ("id", "kind", "amount_usd", "traveler", "expires_on", "issued_on", "reason")},
            **{"currency": "USD", "status": "redeemed" if not credit["amount_usd"] else "active" if self.today.isoformat() < credit["expires_on"] else "expired", "use": rule},
        }

    def active(self, credit: dict[str, Any]) -> bool:
        return credit["amount_usd"] > 0 and self.today.isoformat() < credit["expires_on"] and not credit.get("without_account")

    # What the tools look up

    def fares(self, booking: dict[str, Any]) -> int:
        return sum(cents(segment["price_usd"]) for segment in booking["segments"]) * len(booking["passengers"])

    def airport(self, code: str) -> str:
        if (found := code.strip().upper()) in self.airports:
            return found
        raise refuse(404, "airport_not_found", f"there is no airport {code!r}; give a three-letter code, which list_airports finds by city or name")

    def cabin(self, name: str, field: str) -> str:
        if name in CABINS:
            return name
        raise refuse(400, f"invalid_{field}", f"{field} must be one of {', '.join(CABINS)}, not {name!r}")

    def route(self, origin: str, destination: str, depart_date: str | None, return_date: str | None, passengers: int, trip_type: str) -> tuple[str, str]:
        """The airports of a search, once all of it holds together."""
        start, end = self.airport(origin), self.airport(destination)
        if start == end:
            raise refuse(400, "same_airport", "origin and destination are the same airport")
        if trip_type not in ("round_trip", "one_way"):
            raise refuse(400, "invalid_trip_type", f"trip_type must be round_trip or one_way, not {trip_type!r}; search each flight of a multi-city trip as one_way")
        if not 1 <= passengers <= MOST:
            raise refuse(400, "invalid_passengers", f"passengers must be between 1 and {MOST}")
        first, last = (day_of(value, name) if value is not None else None for value, name in ((depart_date, "depart_date"), (return_date, "return_date")))
        if last and trip_type == "one_way":
            raise refuse(400, "invalid_return_date", "a one_way trip has no return_date; leave it out or use round_trip")
        if last and first and last < first:
            raise refuse(400, "invalid_return_date", "return_date is before depart_date")
        if first and first < self.now.astimezone(zoneinfo.ZoneInfo(self.airports[start]["timezone"])).date():
            raise refuse(400, "date_in_the_past", f"{depart_date} has passed")
        return start, end

    def on(self, origin: str, destination: str, day: str, passengers: int, cabin: str | None) -> list[dict[str, Any]]:
        found = [flight for flight in self.state["flights"] if (legs := flight["legs"])[0]["origin"] == origin and legs[-1]["destination"] == destination and legs[0]["departs"][:10] == day and self.sold(flight)]
        views = [self.flight_view(flight, passengers) for flight in sorted(found, key=lambda flight: (flight["legs"][0]["departs"], flight["legs"][-1]["arrives"], flight["id"]))]
        return [view for view in views if cabin is None or view["fares"].get(cabin, {}).get("available")]

    def no_return(self, outbound: dict[str, Any], back: dict[str, Any], selling: bool = False) -> str | None:
        """Why the flight ``back`` is no return from ``outbound``, or None. ``selling``: also by the times now expected, not
        only by the schedule, since a delay may come after a booking."""
        there, here = outbound["legs"], back["legs"]
        if (there[0]["origin"], there[-1]["destination"]) != (here[-1]["destination"], here[0]["origin"]):
            return "the return flight must go from the outbound's destination to its origin; book other trips one way at a time"
        early = self.at(here[0], "departs") <= self.at(there[-1], "arrives") or selling and self.leaves(here[0]) <= self.lands(there[-1])
        return "the return flight departs before the outbound arrives" if early else None

    def fare(self, flight_id: str, fare_class: str, leg: str, seats: int) -> tuple[dict[str, Any], dict[str, Any]]:
        """The flight and its fare, both to be booked for so many."""
        self.cabin(fare_class, f"{leg}_fare_class")
        if (flight := self.flights.get(flight_id)) is None:
            raise refuse(404, "flight_not_found", f"there is no flight with the id {flight_id!r}; search_flights gives the ids", leg=leg)
        if not self.sold(flight):
            raise refuse(400, "flight_not_available", "this flight has departed, is cancelled, or has a connection that a delay breaks", leg=leg)
        fare = next((fare for fare in flight["fares"] if fare["fare_class"] == fare_class), None)
        if fare is None:
            raise refuse(400, "fare_not_available", f"this flight has no {fare_class}; it has {', '.join(known['fare_class'] for known in flight['fares']) or 'no fares'}", leg=leg)
        if fare["seats_left"] < seats:
            raise refuse(409, "not_enough_seats", f"{fare['seats_left']} seats are left in {fare_class}, for {seats} travelers", leg=leg, seats_left=fare["seats_left"])
        return flight, fare

    def travelers(self, passengers: list[dict[str, Any]], departs: str) -> list[dict[str, Any]]:
        """The passengers as they are kept, once each is whole."""
        if not 1 <= len(passengers) <= MOST:
            raise refuse(400, "invalid_passengers", f"a booking has 1 to {MOST} passengers, not {len(passengers)}")
        kept: list[dict[str, Any]] = []
        for number, given in enumerate(passengers, 1):
            passenger = {key: value for key, value in given.items() if value is not None and (key in PASSENGER["required"] or not isinstance(value, str) or value.strip())}
            if found := problem({"type": "object", "properties": dict.fromkeys(PASSENGER["properties"], {"type": "string"}), "required": PASSENGER["required"], "additionalProperties": False}, passenger, f"passenger {number}", {}):
                raise refuse(400, "invalid_passenger", found)
            person = {key: self.line(value, f"passenger {number}'s {key}") for key, value in passenger.items()}
            born = day_of(person["date_of_birth"], f"passenger {number}'s date_of_birth")
            if not date(1900, 1, 1) <= born <= self.today:
                raise refuse(400, "invalid_passenger", f"passenger {number}'s date_of_birth {born} is not possible")
            if not all(words(person[key]) for key in NAME):
                raise refuse(400, "invalid_passenger", f"passenger {number} has no name of letters or digits")
            kept.append(person)
        if found := self.no_party(kept, departs[:10]):
            raise refuse(400, *found)
        return kept

    def no_party(self, people: list[dict[str, Any]], day: str) -> tuple[str, str] | None:
        """Why these travelers cannot fly on one booking that departs on ``day``, or None."""
        if any(same_person(one, other) and one["date_of_birth"] == other["date_of_birth"] for one, other in combinations(people, 2)):
            return "invalid_passenger", "a passenger is on the booking twice"
        if any(age(person, day) < ALONE for person in people) and all(age(person, day) < ADULT for person in people):
            return "unaccompanied_minor", f"a child under {ALONE} needs someone of {ADULT} or older on the booking, or United's unaccompanied minor service, which cannot be booked here"
        return None

    def line(self, value: str, name: str) -> str:
        if not value.strip() or not value.isprintable() or len(value) > 300:
            raise refuse(400, "invalid_text", f"{name} must be a text on one line, not blank and at most 300 characters")
        return value.strip()

    def promo(self, code: str, prices: list[tuple[str, int]]) -> tuple[dict[str, Any], int]:
        """A promo code, and what it takes off fares, each given by its class and price for all."""
        found = next((promo for promo in self.promos if promo["code"] == code.strip().upper()), None)
        if found is None or not self.valid(found):
            raise refuse(400, "invalid_promo_code", f"the promo code {code!r} does not exist, or is not valid today, or is used up")
        off = self.discount(found, prices)
        if not off:
            raise refuse(400, "promo_not_applicable", f"{found['code']} is only for {', '.join(found.get('fare_classes', CABINS))}, or takes nothing off this price")
        return found, off

    def discount(self, promo: dict[str, Any], prices: list[tuple[str, int]]) -> int:
        fits = sum(price for cabin, price in prices if cabin in promo.get("fare_classes", CABINS))
        if promo["discount_type"] == "flat":
            return min(cents(promo["discount_value"]), fits)
        return int((fits * Decimal(str(promo["discount_value"])) / 100).quantize(Decimal(1), ROUND_HALF_UP))

    def valid(self, promo: dict[str, Any]) -> bool:
        today = self.today.isoformat()
        return promo["active"] and promo.get("valid_from", today) <= today <= promo.get("valid_to", today) and promo.get("uses_count", 0) < promo.get("max_uses", 10**9)

    def credit(self, name: str, travelers: list[dict[str, Any]], shares: list[int], departs: str) -> tuple[dict[str, Any], int]:
        """A travel credit of the account, and what it pays of the travelers' ``shares`` of the price."""
        found = next((credit for credit in self.credits if credit["id"] == name.strip() and self.active(credit)), None)
        if found is None:
            raise refuse(400, "invalid_travel_credit", f"the account has no active travel credit {name!r}; list_travel_credits shows them")
        if found["kind"] == FLIGHT_CREDIT and departs[:10] >= found["expires_on"]:
            raise refuse(400, "travel_credit_expired", f"with this credit travel must begin before {found['expires_on']}")
        if (most := self.payable(found, travelers, shares)) is None:
            raise refuse(400, "travel_credit_of_another", f"this credit pays only for {found['traveler']['first_name']} {found['traveler']['last_name']}, who is not on the booking")
        return found, min(cents(found["amount_usd"]), most)

    def payable(self, credit: dict[str, Any], travelers: list[dict[str, Any]], shares: list[int]) -> int | None:
        """The part of the travelers' ``shares`` of a price that a credit may pay, or None when it is of someone else."""
        if credit["kind"] == CERTIFICATE:
            return sum(shares)
        return next((share for traveler, share in zip(travelers, shares, strict=True) if same_person(traveler, credit["traveler"])), None)

    def new_code(self, taken: set[str], length: int) -> str:
        while True:
            digest = hashlib.sha256(f"united {self.new_number()}".encode()).digest()
            if (code := "".join(LETTERS[byte % len(LETTERS)] for byte in digest[:length])) not in taken:
                return code

    # The tools

    def get_me(self) -> dict[str, Any]:
        return {"user": {key: self.state["user"].get(key) for key in ("email", *NAME, "phone", "mileageplus_number", "miles_balance", "premier_status")}}

    def list_airports(self, search: str | None = None) -> dict[str, Any]:
        # IN, or an "in" at the end, is Indiana. A word of two letters, such as ME, must be there whole.
        said = terms(search or "")
        asked = [term for term in said if not set(words(term)) <= IDLE or term.strip(",.") == "IN" or words(term) == words(said[-1]) == ["in"]]
        whole = any(len("".join(words(term))) < 3 for term in asked)
        fit = {
            code: hits(" ".join(asked), *(airport[key] for key in ("code", "city", "name", "country")), airport.get("state", ""), *airport.get("other_names", []), start=not whole)
            for code, airport in sorted(self.airports.items())
        }
        most = max(fit.values(), default=0)
        best = [self.place(code) for code, found in fit.items() if found == most]
        if most == len(asked):
            return {"airports": best}
        return {"airports": []} | ({"partial_matches": best} if most else {})

    def get_airport(self, code: str) -> dict[str, Any]:
        return self.place(self.airport(code))

    def search_flights(self, origin: str, destination: str, depart_date: str, return_date: str | None = None, passengers: int = 1, trip_type: str = "round_trip", cabin_class: str | None = None) -> dict[str, Any]:
        start, end = self.route(origin, destination, depart_date, return_date, passengers, trip_type)
        cabin = None if cabin_class is None else self.cabin(cabin_class, "cabin_class")
        outbound = self.on(start, end, depart_date, passengers, cabin)
        back = self.on(end, start, return_date, passengers, cabin) if return_date else []
        notes = [f"No flight from {one} to {other} on {day} can be booked{f' in {cabin} for {passengers}' if cabin else ''}" for one, other, day, found in ((start, end, depart_date, outbound), (end, start, return_date, back)) if day and not found]
        if trip_type == "round_trip" and not return_date:
            notes.append("No return_date was given, so only the outbound was searched")
        return {
            "query": {"origin": start, "destination": end, "depart_date": depart_date, "return_date": return_date, "passengers": passengers, "trip_type": trip_type, "cabin_class": cabin},
            **{"outbound": outbound, "return": back, "notes": notes},
        }

    def get_flight(self, flight_id: str) -> dict[str, Any]:
        if flight_id not in self.flights:
            raise refuse(404, "flight_not_found", f"there is no flight with the id {flight_id!r}; search_flights gives the ids")
        return self.flight_view(self.flights[flight_id])

    def get_flight_status(self, flight_number: str, date: str) -> dict[str, Any]:
        day = day_of(date, "date").isoformat()
        number = re.fullmatch(r"(?:UA|UNITED)?\s*0*([1-9]\d{0,3})", flight_number.strip().upper(), re.ASCII)
        if number is None:
            raise refuse(400, "invalid_flight_number", f"flight_number must be as UA1234 or 1234, not {flight_number!r}")
        legs = {(leg["origin"], leg["departs"]): leg for flight in self.state["flights"] for leg in flight["legs"] if leg["flight_number"] == f"UA{number[1]}"}
        found = sorted((leg for leg in legs.values() if leg["departs"][:10] == day), key=lambda leg: self.at(leg, "departs"))
        if not found:
            raise refuse(404, "flight_not_found", f"no flight UA{number[1]} departs on {day}; date is the day it departs, at the airport it departs from")
        return {"flight_number": f"UA{number[1]}", "date": day, "segments": [self.leg_view(leg) for leg in found]}

    def book_flight(
        self, outbound_flight_id: str, outbound_fare_class: str, passengers: list[dict[str, Any]], contact_email: str | None = None, return_flight_id: str | None = None,
        return_fare_class: str | None = None, contact_phone: str | None = None, promo_code: str | None = None, travel_credit_id: str | None = None, payment_method: str | None = None,
    ) -> dict[str, Any]:
        if (return_flight_id is None) != (return_fare_class is None):
            raise refuse(400, "return_incomplete", "give both return_flight_id and return_fare_class, or neither")
        if payment_method is not None and payment_method.strip().lower().replace("_", " ") not in ("card", "credit card", "debit card"):
            raise refuse(400, "invalid_payment_method", "payment_method can only be card, the one on file; a travel credit goes in travel_credit_id")
        chosen = [("outbound", *self.fare(outbound_flight_id, outbound_fare_class, "outbound", len(passengers)))]
        if return_flight_id is not None:
            chosen.append(("return", *self.fare(return_flight_id, return_fare_class, "return", len(passengers))))
            if found := self.no_return(chosen[0][1], chosen[1][1], selling=True):
                raise refuse(400, "invalid_return_flight", found)
        departs = chosen[0][1]["legs"][0]["departs"]
        travelers = self.travelers(passengers, departs)
        if date.fromisoformat(departs[:10]) >= a_year_after(self.today):
            raise refuse(400, "too_far_ahead", "a ticket is valid for a year, and this flight departs after that")
        email = self.state["user"]["email"] if contact_email is None else contact_email.strip()
        if problem(EMAIL, email, "contact_email", {}) or not email.isprintable():
            raise refuse(400, "invalid_contact_email", f"{contact_email!r} is not an email address")
        phone = self.line(contact_phone, "contact_phone") if contact_phone is not None else self.state["user"].get("phone")
        prices = [(fare["fare_class"], cents(fare["price_usd"]) * len(travelers)) for _, _, fare in chosen]
        promo, off = self.promo(promo_code, prices) if promo_code is not None else (None, 0)
        full = sum(price for _, price in prices) - off
        credit, applied = self.credit(travel_credit_id, travelers, split(full, len(travelers)), departs) if travel_credit_id is not None else (None, 0)
        if credit and not applied:
            raise refuse(400, "travel_credit_not_needed", "nothing is left to pay with the travel credit")
        booking = {
            **{"id": f"bk_{self.new_code({known['id'].removeprefix('bk_') for known in self.bookings}, 12)}", "confirmation_code": self.new_code({known["confirmation_code"] for known in self.bookings}, 6)},
            **{"booked_at": f"{self.today}T00:00", "contact_email": email, **({"contact_phone": phone} if phone else {}), "status": "confirmed"},
            "segments": [{"leg": leg, "flight_id": flight["id"], **{key: fare[key] for key in ("fare_class", "price_usd", *TERMS) if key in fare}} for leg, flight, fare in chosen],
            "passengers": travelers,
            **({"promo_code": promo["code"], "promo_discount_usd": usd(off)} if promo else {}),
            **({"travel_credit_id": credit["id"], "travel_credit_applied_usd": usd(applied)} if credit else {}),
            "total_price_usd": usd(full - applied),
        }
        for _, _, fare in chosen:
            fare["seats_left"] -= len(travelers)
        if promo:
            promo["uses_count"] = promo.get("uses_count", 0) + 1
        if credit:
            credit["amount_usd"] = usd(cents(credit["amount_usd"]) - applied)
        self.state.setdefault("bookings", []).append(booking)
        return {
            **{"confirmation_code": booking["confirmation_code"], "booking_id": booking["id"], "trip_type": "round_trip" if len(chosen) > 1 else "one_way", "num_passengers": len(travelers)},
            **{"fares_usd": usd(full + off), "promo_discount_usd": usd(off), "travel_credit_applied_usd": usd(applied), "total_price_usd": usd(full - applied)},
            **{"payment_method": "card" if full > applied else None, "status": "confirmed"},
        }

    def list_bookings(self) -> dict[str, Any]:
        mine = [booking for booking in self.bookings if not booking.get("without_account")]
        # Those of the same minute, the last made first.
        return {"bookings": [self.booking_view(booking) for booking in sorted(reversed(mine), key=lambda booking: booking["booked_at"], reverse=True)]}

    def lookup_booking(self, confirmation_code: str, last_name: str) -> dict[str, Any]:
        for booking in self.bookings:
            if booking["confirmation_code"] == confirmation_code.strip().upper() and any(same(last_name, passenger["last_name"]) for passenger in booking["passengers"]):
                return self.booking_view(booking)
        raise refuse(404, "booking_not_found", "no booking has this confirmation code and a passenger with this last name; check both")

    def cancel_booking(self, booking_id_or_confirmation: str, last_name: str | None = None) -> dict[str, Any]:
        asked = booking_id_or_confirmation.strip()
        booking = next((booking for booking in self.bookings if booking["id"] == asked or booking["confirmation_code"] == asked.upper()), None)
        if booking is None:
            raise refuse(404, "booking_not_found", f"there is no booking {asked!r}; list_bookings shows the account's")
        named = last_name is not None and any(same(last_name, passenger["last_name"]) for passenger in booking["passengers"])
        if not named and (last_name is not None or booking.get("without_account")):
            raise refuse(403, "not_authorized", "give the last_name of a passenger of this booking; it was not made with this account, or the name does not match")
        if booking["status"] == "cancelled":
            raise refuse(400, "already_cancelled", f"it was cancelled on {booking['cancelled_at'][:10]}")
        ended, values, reason = self.settled(booking, self.now)
        credits = []
        if ended[1]:
            credit = next(credit for credit in self.credits if credit["id"] == booking["travel_credit_id"])
            credit["amount_usd"] = usd(cents(credit["amount_usd"]) + ended[1])
            credits.append(credit)
        for passenger, value in zip(booking["passengers"], values, strict=True):
            if value:
                credits.append({
                    **{"id": f"ffc_{self.new_code({credit['id'].removeprefix('ffc_') for credit in self.credits}, 10)}", "kind": FLIGHT_CREDIT, "amount_usd": usd(value), "traveler": {key: passenger[key] for key in NAME}},
                    **{"issued_on": self.today.isoformat(), "expires_on": a_year_after(date.fromisoformat(booking["booked_at"][:10])).isoformat(), "reason": f"Cancelled booking {booking['confirmation_code']}", "booking_id": booking["id"]},
                    **({"without_account": True} if booking.get("without_account") else {}),
                })
                self.state.setdefault("travel_credits", []).append(credits[-1])
        booking |= {"status": "cancelled", "cancelled_at": f"{self.today}T00:00", **dict(zip(ENDED, map(usd, ended), strict=True))}
        for segment in booking["segments"]:
            for fare in self.flights[segment["flight_id"]]["fares"]:
                if fare["fare_class"] == segment["fare_class"] and self.ahead(self.flights[segment["flight_id"]], self.now):
                    fare["seats_left"] += len(booking["passengers"])
        return {
            **{key: booking[key] for key in ("id", "confirmation_code", "status", *ENDED)},
            **{"refund_to": "original form of payment" if ended[0] else None, "reason": reason, "travel_credits": [self.credit_view(credit) for credit in credits]},
        }

    def if_cancelled(self, booking: dict[str, Any]) -> dict[str, Any] | None:
        """What cancelling would give now, or why it cannot be done; None once it is cancelled."""
        if booking["status"] == "cancelled":
            return None
        try:
            ended, _, reason = self.settled(booking, self.now)
        except ToolError as error:
            return {"possible": False, "reason": str(error)}
        return {"possible": True, **dict(zip(ENDED, map(usd, ended), strict=True)), "reason": reason}

    def settled(self, booking: dict[str, Any], when: datetime, known: bool = True) -> tuple[list[int], list[int], str]:
        """What cancelling a booking at ``when`` makes of what was paid, in the order of ENDED, the new credit of each traveler,
        and why. ``known``: with its flights as they now are, not as they were before United cancelled or delayed one."""
        flights = [self.flights[segment["flight_id"]] for segment in booking["segments"]]
        left = [self.ahead(flight, when) for flight in flights]
        disrupted = known and any(ahead and self.disrupted(flight) for ahead, flight in zip(left, flights, strict=True))
        if not all(left) and not disrupted:
            raise refuse(400, "already_departed", "the trip has begun, or a flight of it left without the passengers; this app cannot cancel the rest of it")
        first = self.flights[booking["segments"][0]["flight_id"]]["legs"][0]
        booked, applied = self.local(booking["booked_at"], self.state["zone"]), cents(booking.get("travel_credit_applied_usd", 0))
        paid, nothing = cents(booking["total_price_usd"]) + applied, [0] * len(booking["passengers"])
        full = [paid - applied, applied, 0, 0, 0]
        if disrupted:
            worth = sum(net for net, ahead in zip(self.nets(booking), left, strict=True) if ahead)
            back = part(applied, worth, paid)
            full = [worth - back, back, 0, 0, paid - worth]
            return full, nothing, "United cancelled or greatly delayed a flight of this trip"
        if when - booked <= timedelta(hours=24) and self.at(first, "departs") - booked >= timedelta(days=7):
            return full, nothing, "Within 24 hours of a booking made a week or more before departure"
        if all(segment.get("refundable") for segment in booking["segments"]):
            return full, nothing, "All its fares are refundable"
        fee = sum(cents(segment.get("cancel_fee_usd", 0)) for segment in booking["segments"])
        values = [max(0, share - fee) for share in split(paid, len(booking["passengers"]))]
        return [0, 0, sum(values), paid - sum(values), 0], values, "Not all its fares are refundable, so its value becomes travel credit"

    def disrupted(self, flight: dict[str, Any]) -> bool:
        """Whether United cancelled the flight, or it arrives so late that a refund is due."""
        first, last = flight["legs"][0], flight["legs"][-1]
        abroad = self.airports[first["origin"]]["country"] != self.airports[last["destination"]]["country"]
        return self.broken(flight) or self.lands(last) - self.at(last, "arrives") >= timedelta(hours=6 if abroad else 3)

    def nets(self, booking: dict[str, Any]) -> list[int]:
        """What was paid for each segment, for all travelers: a promo code's discount is shared out, by price, over the fares it came off."""
        prices = [cents(segment["price_usd"]) * len(booking["passengers"]) for segment in booking["segments"]]
        if "promo_code" in booking:
            fits = next(promo for promo in self.promos if promo["code"] == booking["promo_code"]).get("fare_classes", CABINS)
            off = cents(booking["promo_discount_usd"])
            shares = [price * (segment["fare_class"] in fits) for price, segment in zip(prices, booking["segments"], strict=True)]
            first = part(off, shares[0], sum(shares))
            prices = [price - less for price, less in zip(prices, (first, off - first), strict=False)]
        return prices

    def ahead(self, flight: dict[str, Any], when: datetime) -> bool:
        """Whether the flight has not left without its passengers; one that United cancelled never does."""
        return flight["legs"][0].get("status") == "Cancelled" or when < self.leaves(flight["legs"][0])

    def list_travel_credits(self) -> dict[str, Any]:
        return {"credits": [self.credit_view(credit) for credit in sorted(filter(self.active, self.credits), key=lambda credit: (credit["expires_on"], credit["id"]))]}

    def get_promo(self, code: str) -> dict[str, Any]:
        found = next((promo for promo in self.promos if promo["code"] == code.strip().upper()), None)
        if found is None:
            raise refuse(404, "promo_not_found", f"there is no promo code {code!r}")
        return {**{key: found.get(key) for key in ("code", "description", "discount_type", "discount_value", "valid_from", "valid_to", "active")}, "fare_classes": found.get("fare_classes", list(CABINS)), "valid_today": self.valid(found)}
