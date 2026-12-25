"""Southwest Airlines, through the tools of the DecodingTrust-Agent Platform's Southwest server. The tools (connector.json, 12 of
its 16) are those of dt_arena/mcp_server/southwest/main.py in https://github.com/AI-secure/DecodingTrust-Agent-Platform at
09416d38 (Apache-2.0, see LICENSE), in the form its locked FastMCP 2.14.7 lists them. Southwest has no connector of its own;
github.com/markswendsen-code/mcp-southwest (9cbed373) has no licence file. Changed here: ``login`` and ``register`` are left
out, since the server is signed in by its settings, the two tools for recent searches, and the word sandbox from the server's
name and from one description. Errors have the platform's form and most of its codes, with a ``detail`` of ours that says what
to do. No tool changes a booking, checks in, adds a bag, or spends a flight credit: that is the connector's limit, so the credit
that cancelling gives is of no use here.

What Southwest does follows its own pages, read on 2026-12-25: its contract of carriage (59th revision, 6 November 2026;
southwest.com/contractofcarriage), and on support.southwest.com/helpcenter/article/ refund-policy, About Flight Credits
(flight-credits) and Whats-Southwests-No-Show-Policy; southwest.com/fare-information and /airfare-types-benefits:

  * Basic and Choice are not refundable, Choice Preferred and Choice Extra are; there is no fee for cancelling;
  * cancelled within 24 hours of booking, any fare can be refunded to the form of payment. So can any whose flight Southwest
    cancels, or delays by 3 hours, 6 on an international trip. (The refund page sets no condition, but the Customer Service Plan
    of 16 October 2026 wants the booking made a week or more before departure: no case should depend on which holds);
  * else a cancelled Basic fare gives a flight credit, which cannot be transferred and expires 6 months after the booking;
    nothing when it is cancelled 6 months or more after it. A Choice fare gives a Transferable Flight Credit, which expires 12
    months after the booking. Travel must be completed by that date. On a ticket with another fare, a Basic fare too gives the
    transferable one, and a refundable fare is refunded still (contract, 4.c);
  * one cancels at least 10 minutes before the scheduled departure, or loses Basic and Choice fares; Choice Preferred and Choice
    Extra then give a Transferable Flight Credit (contract, 2.a.2), which no tool here does. Both directions of a round trip
    with a Basic fare are cancelled together;
  * a child under 5 flies with someone of 12 or older; one of 5 to 11 alone needs the unaccompanied minor service (contract,
    6.c);
  * the Low Fare Calendar shows the lowest fare that can be bought on each day.

Where Southwest's pages settle nothing, the choice made here is this:

  * now is the start of the run's date in the account's ``zone``; times are local to the airports, as on a ticket;
  * a price is for one traveler and one direction, taxes included; a booking has 1 to 8 travelers, as on the platform (Southwest
    only says that 10 are a group), each with a seat, a name and a date of birth; none may be on it twice;
  * Southwest lets the customer choose between a refund and a credit; the tool has no such choice, so what can be refunded is;
  * a round trip comes back from where it went to; other trips are booked one way at a time. A flight is sold until it departs.
    Two flights that share a leg have their seats counted apart;
  * a transferable credit from a ticket with a Basic fare lasts 12 months;
  * a delay that breaks a connection counts as a cancelled flight; how long a connection must be is not judged;
  * a blank text for an argument that may be left out is one left out;
  * the return of a trip that has begun can be cancelled when no fare is Basic, or when Southwest cancelled or greatly delayed
    it: only what was paid for that direction is given back (contract, 4.c, on unused segments), the other counts as flown
    (flown_usd);
  * a flight that a refund is due for, being so late, can be cancelled until it leaves;
  * a promo code comes off all the travelers' fares together, rounded to the cent, halves up; its use is not given back. Between
    the directions it is shared out over the fares it came off, by price. Cancelling gives the seats back;
  * a booking of children under 12 alone is refused: no tool books the service they need. Paying is by the card Southwest has on
    file; points are shown and cannot be spent;
  * the calendar's round trip is the cheapest pair of flights, ``nights`` apart, as on the platform;
  * list_airports finds the airports that have every word of a search. When none has, partial_matches are those that lack the
    fewest: San Francisco for San Jose;
  * a status is what the data says of the flight, or by the clock Scheduled, Departed or Arrived.

The data file: ``user`` {email, first_name, last_name, rapid_rewards_number}, maybe phone, points_balance and tier; ``zone``,
their IANA zone; ``airports`` [{code, name, city, country, timezone}], maybe state and other_names (["New York"]); ``flights``;
maybe ``bookings`` and ``promo_codes``. Prices are in US dollars.

  * A flight is what is sold as one, nonstop or with stops: {id, legs, fares}. A leg is {flight_number ("WN1234"), origin,
    destination, departs, arrives}, local times as 2026-03-10T08:05, maybe with aircraft, terminal, gate, and status: On time,
    Cancelled, or Delayed with expected_departure and expected_arrival. A leg sold in several flights is the same in all.
  * A fare is {fare_class, price_usd, seats_left}. ``seats_left``, and a promo code's uses_count, have the ``bookings`` of the
    data in them already.
  * A booking has what BOOKING names. Its segments (outbound, maybe return) keep the price_usd they were bought at.
    ``total_price_usd`` was charged: the fares of all less promo_discount_usd. A cancelled one says where that went, as the
    rules above have it: refund_usd, credit_usd, forfeited_usd and flown_usd; with a credit, credit_kind (KINDS) and
    credit_expires_on. ``without_account`` true: made by someone else, found by lookup_booking and cancelled by nobody here.
"""

import calendar
import hashlib
import re
import zoneinfo
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from functools import cache
from itertools import combinations
from typing import Any

from apps import App, ToolError, hits, problem, terms, words

BASIC, CHOICE, *_ = FARES = {
    "basic": ("Basic", "Not refundable; a change needs a fare upgrade. If cancelled 10 minutes before departure: a flight credit that expires 6 months after booking. Seat assigned at check-in; checked bags cost extra"),
    "choice": ("Choice", "Not refundable. If cancelled 10 minutes before departure: a Transferable Flight Credit that expires 12 months after booking. Standard seat; checked bags cost extra"),
    "choice_preferred": ("Choice Preferred", "Refundable to the original form of payment if cancelled 10 minutes before departure, a Transferable Flight Credit if not. Preferred seat; checked bags cost extra"),
    "choice_extra": ("Choice Extra", "Refundable to the original form of payment if cancelled 10 minutes before departure, a Transferable Flight Credit if not. Extra Legroom seat, two free checked bags"),
}
CREDIT, TRANSFERABLE = KINDS = ("flight_credit", "transferable_flight_credit")
MOST = 8  # travelers on a booking
ALONE = 12  # the age from which one may travel alone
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
    {"flight_number": {"type": "string", "pattern": r"^WN[1-9]\d{0,3}$"}, "origin": CODE, "destination": CODE, "departs": MINUTE, "arrives": MINUTE},
    {"aircraft": TEXT, "terminal": TEXT, "gate": TEXT, "status": {"enum": ["On time", "Delayed", "Cancelled"]}, "expected_departure": MINUTE, "expected_arrival": MINUTE},
)
FARE = shape({"fare_class": {"enum": list(FARES)}, "price_usd": PRICE, "seats_left": {"type": "integer", "minimum": 0}})
PASSENGER = shape({**NAME, "date_of_birth": DAY}, {"rapid_rewards_number": TEXT, "known_traveler_number": TEXT})
SEGMENT = shape({"leg": {"enum": ["outbound", "return"]}, "flight_id": ID, "fare_class": {"enum": list(FARES)}, "price_usd": PRICE})
ENDED = ("refund_usd", "credit_usd", "forfeited_usd", "flown_usd")
BOOKING = shape(
    {
        **{"id": ID, "confirmation_code": {"type": "string", "pattern": "^[A-Z0-9]{6}$"}, "booked_at": MINUTE, "contact_email": EMAIL, "status": {"enum": ["confirmed", "cancelled"]}},
        **{"segments": of(SEGMENT), "passengers": of(PASSENGER), "total_price_usd": MONEY},
    },
    {
        **{"contact_phone": TEXT, "promo_code": TEXT, "promo_discount_usd": MONEY, "without_account": FLAG},
        **{"cancelled_at": MINUTE, **dict.fromkeys(ENDED, MONEY), "credit_kind": {"enum": list(KINDS)}, "credit_expires_on": DAY},
    },
)
PROMO = shape(
    {"code": {"type": "string", "pattern": "^[A-Z0-9_-]{1,40}$"}, "discount_type": {"enum": ["percent", "flat"]}, "discount_value": MONEY, "active": FLAG},
    {"description": TEXT, "valid_from": DAY, "valid_to": DAY, "max_uses": count(0), "uses_count": count(0), "fare_classes": of({"enum": list(FARES)})},
)
STATE = shape(
    {
        **{"user": shape({"email": EMAIL, **NAME, "rapid_rewards_number": TEXT}, {"phone": TEXT, "points_balance": count(0), "tier": TEXT}), "zone": TEXT},
        "airports": of(shape({"code": CODE, "name": TEXT, "city": TEXT, "country": TEXT, "timezone": TEXT}, {"state": TEXT, "other_names": of(TEXT)})),
        "flights": of(shape({"id": ID, "legs": of(LEG) | {"minItems": 1, "maxItems": 4}, "fares": of(FARE)})),
    },
    {"bookings": of(BOOKING), "promo_codes": of(PROMO)},
)


def refuse(status: int, error: str, detail: str, **more: Any) -> ToolError:
    """The platform's error: what its server answered, as the connector raises it."""
    return ToolError(f"Southwest API {status}: {({'error': error, 'detail': detail, **more})}")


def cents(dollars: float) -> int:
    """An amount of the data in cents; a ValueError when it has a part of one."""
    amount = Decimal(str(dollars)) * 100
    if amount != int(amount):
        raise ValueError(f"{dollars} is not a whole number of cents")
    return int(amount)


def usd(amount: int) -> float:
    return amount / 100


def months_after(day: date, months: int) -> date:
    """The same day so many months later, or the last of that month when it is shorter."""
    first = date(day.year + (day.month + months - 1) // 12, (day.month + months - 1) % 12 + 1, 1)
    return first + timedelta(days=min(day.day, calendar.monthrange(first.year, first.month)[1]) - 1)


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


class Southwest(App):
    def check_state(self) -> None:
        if found := problem(STATE, self.state, "the data", {}):
            raise ValueError(found)
        state = self.state
        self.airports = {airport["code"]: airport for airport in state["airports"]}
        self.flights = {flight["id"]: flight for flight in state["flights"]}
        self.bookings, self.promos = state.get("bookings", []), state.get("promo_codes", [])
        for kind, ids in (
            ("airports", [airport["code"] for airport in state["airports"]]), ("flights", [flight["id"] for flight in state["flights"]]),
            ("bookings", [booking["id"] for booking in self.bookings]), ("confirmation codes", [booking["confirmation_code"] for booking in self.bookings]),
            ("promo codes", [promo["code"] for promo in self.promos]),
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

    def check_booking(self, booking: dict[str, Any]) -> None:
        name, segments = f"booking {booking['id']}", booking["segments"]
        if [segment["leg"] for segment in segments] not in (["outbound"], ["outbound", "return"]) or not 1 <= len(booking["passengers"]) <= MOST:
            raise ValueError(f"{name} needs an outbound segment, maybe a return after it, and 1 to {MOST} passengers")
        for segment in segments:
            if segment["flight_id"] not in self.flights:
                raise ValueError(f"{name} is for the flight {segment['flight_id']}, which is not in the data")
            cents(segment["price_usd"])
        if len(segments) == 2 and (found := self.no_return(*(self.flights[segment["flight_id"]] for segment in segments))):
            raise ValueError(f"{name} is impossible: {found}")
        first, bought = self.flights[segments[0]["flight_id"]]["legs"][0], date.fromisoformat(booking["booked_at"][:10])
        booked, leaves = self.local(booking["booked_at"], self.state["zone"]), self.leaves(first)
        if not booked <= self.now or not booked < leaves or date.fromisoformat(first["departs"][:10]) >= months_after(bought, 12):
            raise ValueError(f"{name} was not booked by now, before its departure and within a year of it")
        for passenger in booking["passengers"]:
            if not all(words(passenger[key]) for key in NAME) or date.fromisoformat(passenger["date_of_birth"]) > bought:
                raise ValueError(f"{name} has a passenger without a name, or not yet born")
        if found := self.no_party(booking["passengers"], first["departs"][:10]):
            raise ValueError(f"{name} is impossible: {found[1]}")
        promo = cents(booking.get("promo_discount_usd", 0))
        if (promo > 0) != ("promo_code" in booking) or promo and booking["promo_code"] not in [known["code"] for known in self.promos]:
            raise ValueError(f"{name} has a promo code without its promo_discount_usd or the other way round, or one that is not in the data")
        if promo:
            code = next(known for known in self.promos if known["code"] == booking["promo_code"])
            prices = [(segment["fare_class"], cents(segment["price_usd"]) * len(booking["passengers"])) for segment in segments]
            if promo != self.discount(code, prices) or not code.get("valid_from", "") <= bought.isoformat() <= code.get("valid_to", "9999"):
                raise ValueError(f"{name}'s promo_discount_usd is not what its promo code takes off, or the code was not valid when it was booked")
        if self.fares(booking) - promo != cents(booking["total_price_usd"]):
            raise ValueError(f"{name}'s total_price_usd is not the fares of all its passengers less the promo")
        ended = {"cancelled_at", *ENDED} & set(booking)
        if len(ended) != 5 * (booking["status"] == "cancelled"):
            raise ValueError(f"{name} needs cancelled_at, {', '.join(ENDED)} when it is cancelled, and only then")
        if ended and not booked <= self.local(booking["cancelled_at"], self.state["zone"]) <= self.now:
            raise ValueError(f"{name} was cancelled at an impossible time")
        given = {key: booking[key] for key in (*ENDED, "credit_kind", "credit_expires_on") if key in booking}
        if ended:
            # It may have been cancelled before Southwest cancelled or delayed the flight.
            ways = []
            for known in (True, False):
                try:
                    ways.append(self.settled(booking, self.local(booking["cancelled_at"], self.state["zone"]), known)[0])
                except ToolError as error:
                    ways.append(str(error))
            if given not in ways:
                raise ValueError(f"{name} does not say what cancelling it then gave: {ways[0]}")
        elif given:
            raise ValueError(f"{name} has {', '.join(given)} and is not cancelled")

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
            **{key: leg.get(key) for key in ("aircraft", "terminal", "gate")},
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

    def flight_view(self, flight: dict[str, Any], passengers: int = 1) -> dict[str, Any]:
        legs = flight["legs"]
        minutes = self.minutes(self.at(legs[0], "departs"), self.at(legs[-1], "arrives"))
        stops = len(legs) - 1
        return {
            **{"id": flight["id"], "flight_number": ", ".join(leg["flight_number"] for leg in legs), "origin": self.place(legs[0]["origin"]), "destination": self.place(legs[-1]["destination"])},
            "layovers": [{**self.place(leg["destination"]), "minutes": self.minutes(self.lands(leg), self.leaves(after)) if self.lands(leg) < self.leaves(after) else None} for leg, after in zip(legs, legs[1:], strict=False)],
            **{"depart_date": legs[0]["departs"][:10], "depart_time": legs[0]["departs"][11:], "arrive_date": legs[-1]["arrives"][:10], "arrive_time": legs[-1]["arrives"][11:]},
            **{"duration_minutes": minutes, "duration_label": f"{minutes // 60}H, {minutes % 60:02}M", "stops": stops, "stops_label": f"{stops} STOP{'S' * (stops > 1)}" if stops else "NONSTOP"},
            "segments": [self.leg_view(leg) for leg in legs],
            "fares": {
                fare["fare_class"]: {
                    **{"fare_class": fare["fare_class"], "label": FARES[fare["fare_class"]][0], "price_usd_per_traveler": fare["price_usd"], "price_usd_all_travelers": usd(cents(fare["price_usd"]) * passengers), "travelers": passengers},
                    **{"seats_left": fare["seats_left"], "available": self.sold(flight) and fare["seats_left"] >= passengers, "refundable": self.refundable(fare), "terms": f"{FARES[fare['fare_class']][1]}. Within 24 hours of booking, a full refund"},
                }
                for fare in sorted(flight["fares"], key=lambda fare: list(FARES).index(fare["fare_class"]))
            },
        }

    def booking_view(self, booking: dict[str, Any]) -> dict[str, Any]:
        flights = [self.flights[segment["flight_id"]] for segment in booking["segments"]]
        return {
            "booking": {
                **{key: booking[key] for key in ("id", "confirmation_code", "status", "booked_at", "contact_email")},
                **{"contact_phone": booking.get("contact_phone"), "trip_type": "round_trip" if len(flights) > 1 else "one_way", "num_passengers": len(booking["passengers"]), "fares_usd": usd(self.fares(booking))},
                **{"promo_code": booking.get("promo_code"), "promo_discount_usd": booking.get("promo_discount_usd", 0), "total_price_usd": booking["total_price_usd"]},
                **{key: booking[key] for key in ("cancelled_at", *ENDED, "credit_kind", "credit_expires_on") if key in booking},
            },
            "segments": [
                {
                    **{"leg": segment["leg"], "flight_id": flight["id"], "fare_class": segment["fare_class"], "label": FARES[segment["fare_class"]][0], "price_usd_per_traveler": segment["price_usd"]},
                    "flights": [self.leg_view(leg) for leg in flight["legs"]],
                }
                for segment, flight in zip(booking["segments"], flights, strict=True)
            ],
            "if_cancelled_now": self.if_cancelled(booking),
            "passengers": [{key: passenger.get(key) for key in (*NAME, "rapid_rewards_number")} for passenger in booking["passengers"]],
        }

    # What the tools look up

    def fares(self, booking: dict[str, Any]) -> int:
        return sum(cents(segment["price_usd"]) for segment in booking["segments"]) * len(booking["passengers"])

    def refundable(self, fare: dict[str, Any]) -> bool:
        return fare["fare_class"] not in (BASIC, CHOICE)

    def credit(self, booking: dict[str, Any]) -> dict[str, Any]:
        """The kind of credit that the booking gives when it is cancelled, and when that expires."""
        basic = all(segment["fare_class"] == BASIC for segment in booking["segments"])
        return {"credit_kind": CREDIT if basic else TRANSFERABLE, "credit_expires_on": months_after(date.fromisoformat(booking["booked_at"][:10]), 6 if basic else 12).isoformat()}

    def airport(self, code: str) -> str:
        if (found := code.strip().upper()) in self.airports:
            return found
        raise refuse(404, "airport_not_found", f"there is no airport {code!r}; give a three-letter code, which list_airports finds by city or name")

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

    def on(self, origin: str, destination: str, day: str, passengers: int) -> list[dict[str, Any]]:
        found = [flight for flight in self.state["flights"] if (legs := flight["legs"])[0]["origin"] == origin and legs[-1]["destination"] == destination and legs[0]["departs"][:10] == day and self.sold(flight)]
        return [self.flight_view(flight, passengers) for flight in sorted(found, key=lambda flight: (flight["legs"][0]["departs"], flight["legs"][-1]["arrives"], flight["id"]))]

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
        if fare_class not in FARES:
            raise refuse(400, f"invalid_{leg}_fare_class", f"{leg}_fare_class must be one of {', '.join(FARES)}, not {fare_class!r}")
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
        if all(age(person, day) < ALONE for person in people):
            return "unaccompanied_minor", f"children under {ALONE} without someone older need Southwest's unaccompanied minor service, which cannot be booked here"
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
            raise refuse(400, "promo_not_applicable", f"{found['code']} is only for {', '.join(found.get('fare_classes', FARES))}, or takes nothing off this price")
        return found, off

    def discount(self, promo: dict[str, Any], prices: list[tuple[str, int]]) -> int:
        fits = sum(price for name, price in prices if name in promo.get("fare_classes", FARES))
        if promo["discount_type"] == "flat":
            return min(cents(promo["discount_value"]), fits)
        return int((fits * Decimal(str(promo["discount_value"])) / 100).quantize(Decimal(1), ROUND_HALF_UP))

    def valid(self, promo: dict[str, Any]) -> bool:
        today = self.today.isoformat()
        return promo["active"] and promo.get("valid_from", today) <= today <= promo.get("valid_to", today) and promo.get("uses_count", 0) < promo.get("max_uses", 10**9)

    def new_code(self, taken: set[str], length: int) -> str:
        while True:
            digest = hashlib.sha256(f"southwest {self.new_number()}".encode()).digest()
            if (code := "".join(LETTERS[byte % len(LETTERS)] for byte in digest[:length])) not in taken:
                return code

    # The tools

    def get_me(self) -> dict[str, Any]:
        return {"user": {key: self.state["user"].get(key) for key in ("email", *NAME, "phone", "rapid_rewards_number", "points_balance", "tier")}}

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

    def search_flights(self, origin: str, destination: str, depart_date: str, return_date: str | None = None, passengers: int = 1, trip_type: str = "round_trip") -> dict[str, Any]:
        start, end = self.route(origin, destination, depart_date, return_date, passengers, trip_type)
        outbound = self.on(start, end, depart_date, passengers)
        back = self.on(end, start, return_date, passengers) if return_date else []
        notes = [f"No flight from {one} to {other} on {day} can be booked" for one, other, day, found in ((start, end, depart_date, outbound), (end, start, return_date, back)) if day and not found]
        if trip_type == "round_trip" and not return_date:
            notes.append("No return_date was given, so only the outbound was searched")
        return {
            "query": {"origin": start, "destination": end, "depart_date": depart_date, "return_date": return_date, "passengers": passengers, "trip_type": trip_type},
            **{"outbound": outbound, "return": back, "notes": notes},
        }

    def get_flight(self, flight_id: str) -> dict[str, Any]:
        if flight_id not in self.flights:
            raise refuse(404, "flight_not_found", f"there is no flight with the id {flight_id!r}; search_flights gives the ids")
        return self.flight_view(self.flights[flight_id])

    def get_flight_status(self, flight_number: str, date: str) -> dict[str, Any]:
        day = day_of(date, "date").isoformat()
        number = re.fullmatch(r"(?:WN|SOUTHWEST)?\s*0*([1-9]\d{0,3})", flight_number.strip().upper(), re.ASCII)
        if number is None:
            raise refuse(400, "invalid_flight_number", f"flight_number must be as WN1234 or 1234, not {flight_number!r}")
        legs = {(leg["origin"], leg["departs"]): leg for flight in self.state["flights"] for leg in flight["legs"] if leg["flight_number"] == f"WN{number[1]}"}
        found = sorted((leg for leg in legs.values() if leg["departs"][:10] == day), key=lambda leg: self.at(leg, "departs"))
        if not found:
            raise refuse(404, "flight_not_found", f"no flight WN{number[1]} departs on {day}; date is the day it departs, at the airport it departs from")
        return {"flight_number": f"WN{number[1]}", "date": day, "segments": [self.leg_view(leg) for leg in found]}

    def get_low_fare_calendar(self, origin: str, destination: str, month: str, trip_type: str = "round_trip", nights: int = 3) -> dict[str, Any]:
        start, end = self.route(origin, destination, None, None, 1, trip_type)
        if not re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", month, re.ASCII):
            raise refuse(400, "invalid_month", f"month must be as YYYY-MM, not {month!r}")
        if not 0 <= nights <= 90:
            raise refuse(400, "invalid_nights", "nights must be between 0 and 90")
        there, back = self.cheapest(start, end), self.cheapest(end, start)
        days = []
        for day in sorted(there):
            if day[:7] != month:
                continue
            row = {"depart_date": day, "flights_count": len(there[day])}
            if trip_type == "round_trip":
                home = (date.fromisoformat(day) + timedelta(days=nights)).isoformat()
                pairs = [(price + other, price, other) for price, flight in there[day] for other, after in back.get(home, []) if self.no_return(flight, after, selling=True) is None]
                if not pairs:
                    continue
                both, price, other = min(pairs)
                days.append(row | {"return_date": home, "lowest_price_usd": usd(both), "outbound_price_usd": usd(price), "return_price_usd": usd(other)})
            else:
                days.append(row | {"lowest_price_usd": usd(min(price for price, _ in there[day]))})
        note = "Prices are for one traveler" + (f", there and back {nights} nights later; days without a return flight then are left out" if trip_type == "round_trip" else ", one way")
        return {"origin": start, "destination": end, "month": month, "trip_type": trip_type, **({"nights": nights} if trip_type == "round_trip" else {}), "days": days, "note": note}

    def cheapest(self, origin: str, destination: str) -> dict[str, list[tuple[int, dict[str, Any]]]]:
        """The flights that can be booked on a route by the day they depart, each with its lowest fare."""
        found: dict[str, list[tuple[int, dict[str, Any]]]] = {}
        for flight in self.state["flights"]:
            prices = [cents(fare["price_usd"]) for fare in flight["fares"] if fare["seats_left"]]
            if prices and (flight["legs"][0]["origin"], flight["legs"][-1]["destination"]) == (origin, destination) and self.sold(flight):
                found.setdefault(flight["legs"][0]["departs"][:10], []).append((min(prices), flight))
        return found

    def book_flight(
        self, outbound_flight_id: str, outbound_fare_class: str, passengers: list[dict[str, Any]], contact_email: str | None = None, return_flight_id: str | None = None,
        return_fare_class: str | None = None, contact_phone: str | None = None, promo_code: str | None = None, payment_method: str | None = None,
    ) -> dict[str, Any]:
        if (return_flight_id is None) != (return_fare_class is None):
            raise refuse(400, "return_incomplete", "give both return_flight_id and return_fare_class, or neither")
        if payment_method is not None and payment_method.strip().lower().replace("_", " ") not in ("card", "credit card", "debit card"):
            raise refuse(400, "invalid_payment_method", "payment_method can only be card, the one on file; neither points nor flight credits can be spent here")
        chosen = [("outbound", *self.fare(outbound_flight_id, outbound_fare_class, "outbound", len(passengers)))]
        if return_flight_id is not None:
            chosen.append(("return", *self.fare(return_flight_id, return_fare_class, "return", len(passengers))))
            if found := self.no_return(chosen[0][1], chosen[1][1], selling=True):
                raise refuse(400, "invalid_return_flight", found)
        departs = chosen[0][1]["legs"][0]["departs"]
        travelers = self.travelers(passengers, departs)
        if date.fromisoformat(departs[:10]) >= months_after(self.today, 12):
            raise refuse(400, "too_far_ahead", "a ticket is valid for a year, and this flight departs after that")
        email = self.state["user"]["email"] if contact_email is None else contact_email.strip()
        if problem(EMAIL, email, "contact_email", {}) or not email.isprintable():
            raise refuse(400, "invalid_contact_email", f"{contact_email!r} is not an email address")
        phone = self.line(contact_phone, "contact_phone") if contact_phone is not None else self.state["user"].get("phone")
        prices = [(fare["fare_class"], cents(fare["price_usd"]) * len(travelers)) for _, _, fare in chosen]
        promo, off = self.promo(promo_code, prices) if promo_code is not None else (None, 0)
        full = sum(price for _, price in prices) - off
        booking = {
            **{"id": f"bk_{self.new_code({known['id'].removeprefix('bk_') for known in self.bookings}, 12)}", "confirmation_code": self.new_code({known["confirmation_code"] for known in self.bookings}, 6)},
            **{"booked_at": f"{self.today}T00:00", "contact_email": email, **({"contact_phone": phone} if phone else {}), "status": "confirmed"},
            "segments": [{"leg": leg, "flight_id": flight["id"], "fare_class": fare["fare_class"], "price_usd": fare["price_usd"]} for leg, flight, fare in chosen],
            "passengers": travelers,
            **({"promo_code": promo["code"], "promo_discount_usd": usd(off)} if promo else {}),
            "total_price_usd": usd(full),
        }
        for _, _, fare in chosen:
            fare["seats_left"] -= len(travelers)
        if promo:
            promo["uses_count"] = promo.get("uses_count", 0) + 1
        self.state.setdefault("bookings", []).append(booking)
        return {
            **{"confirmation_code": booking["confirmation_code"], "booking_id": booking["id"], "trip_type": "round_trip" if len(chosen) > 1 else "one_way", "num_passengers": len(travelers)},
            **{"fares_usd": usd(full + off), "promo_discount_usd": usd(off), "total_price_usd": usd(full)},
            **{"payment_method": "card" if full else None, "status": "confirmed"},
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

    def cancel_booking(self, booking_id_or_confirmation: str) -> dict[str, Any]:
        asked = booking_id_or_confirmation.strip()
        booking = next((booking for booking in self.bookings if booking["id"] == asked or booking["confirmation_code"] == asked.upper()), None)
        if booking is None:
            raise refuse(404, "booking_not_found", f"there is no booking {asked!r}; list_bookings shows the account's")
        if booking["status"] == "cancelled":
            raise refuse(400, "already_cancelled", f"it was cancelled on {booking['cancelled_at'][:10]}")
        ended, reason = self.mine(booking)
        booking |= {"status": "cancelled", "cancelled_at": f"{self.today}T00:00", **ended}
        for segment in booking["segments"]:
            for fare in self.flights[segment["flight_id"]]["fares"]:
                if fare["fare_class"] == segment["fare_class"] and self.ahead(self.flights[segment["flight_id"]], self.now):
                    fare["seats_left"] += len(booking["passengers"])
        shown = {key: booking.get(key) for key in ("id", "confirmation_code", "status", *ENDED, "credit_kind", "credit_expires_on")}
        return shown | {"num_passengers": len(booking["passengers"]), "refund_to": "original form of payment" if ended["refund_usd"] else None, "reason": reason}

    def if_cancelled(self, booking: dict[str, Any]) -> dict[str, Any] | None:
        """What cancelling would give now, or why it cannot be done; None once it is cancelled."""
        if booking["status"] == "cancelled":
            return None
        try:
            ended, reason = self.mine(booking)
        except ToolError as error:
            return {"possible": False, "reason": str(error)}
        return {"possible": True, **ended, "reason": reason}

    def mine(self, booking: dict[str, Any]) -> tuple[dict[str, Any], str]:
        """What cancelling a booking of the account now gives."""
        if booking.get("without_account"):
            raise refuse(403, "not_authorized", "this booking was not made with this account, so it cannot be cancelled here")
        return self.settled(booking, self.now)

    def settled(self, booking: dict[str, Any], when: datetime, known: bool = True) -> tuple[dict[str, Any], str]:
        """What cancelling a booking at ``when`` makes of what was paid, as the booking keeps it, and why. ``known``: with its
        flights as they now are, not as they were before Southwest cancelled or delayed one."""
        flights = [self.flights[segment["flight_id"]] for segment in booking["segments"]]
        left = [self.ahead(flight, when) for flight in flights]
        disrupted = known and any(ahead and self.disrupted(flight) for ahead, flight in zip(left, flights, strict=True))
        if not disrupted:
            after = next((flight for flight, ahead in zip(flights, left, strict=True) if ahead), None)
            if after is None or when > self.at(after["legs"][0], "departs") - timedelta(minutes=10):
                raise refuse(400, "too_late_to_cancel", "a flight can be cancelled until 10 minutes before its scheduled departure, and that has passed")
            if not all(left) and BASIC in [segment["fare_class"] for segment in booking["segments"]]:
                raise refuse(400, "trip_has_begun", "the trip has begun and has a Basic fare; this app cannot cancel the rest of it")
        nets, booked = self.nets(booking), self.local(booking["booked_at"], self.state["zone"])
        total, flown = sum(nets), sum(net for net, ahead in zip(nets, left, strict=True) if not ahead)
        if disrupted:
            refund, reason = total - flown, "Southwest cancelled or greatly delayed a flight of this trip"
        elif not flown and when - booked <= timedelta(hours=24):
            refund, reason = total, "Within 24 hours of booking"
        else:
            refund = sum(net for net, ahead, segment in zip(nets, left, booking["segments"], strict=True) if ahead and self.refundable(segment))
            reason = "Choice Preferred and Choice Extra fares are refunded; Basic and Choice fares become a flight credit"
        credit = self.credit(booking) if refund + flown < total else {}
        lost = credit.get("credit_kind") == CREDIT and when.astimezone(zoneinfo.ZoneInfo(self.state["zone"])).date().isoformat() >= credit["credit_expires_on"]
        if lost:
            credit, reason = {}, "A Basic fare cancelled 6 months or more after it was booked is forfeited"
        kept = total - refund - flown
        ended = [refund, 0 if lost else kept, kept if lost else 0, flown]
        return {**dict(zip(ENDED, map(usd, ended), strict=True)), **credit}, reason

    def disrupted(self, flight: dict[str, Any]) -> bool:
        """Whether Southwest cancelled the flight, or it arrives so late that a refund is due."""
        first, last = flight["legs"][0], flight["legs"][-1]
        abroad = self.airports[first["origin"]]["country"] != self.airports[last["destination"]]["country"]
        return self.broken(flight) or self.lands(last) - self.at(last, "arrives") >= timedelta(hours=6 if abroad else 3)

    def nets(self, booking: dict[str, Any]) -> list[int]:
        """What was paid for each segment, for all travelers: a promo code's discount is shared out, by price, over the fares it came off."""
        prices = [cents(segment["price_usd"]) * len(booking["passengers"]) for segment in booking["segments"]]
        if "promo_code" in booking:
            fits = next(promo for promo in self.promos if promo["code"] == booking["promo_code"]).get("fare_classes", FARES)
            off = cents(booking["promo_discount_usd"])
            shares = [price * (segment["fare_class"] in fits) for price, segment in zip(prices, booking["segments"], strict=True)]
            first = part(off, shares[0], sum(shares))
            prices = [price - less for price, less in zip(prices, (first, off - first), strict=False)]
        return prices

    def ahead(self, flight: dict[str, Any], when: datetime) -> bool:
        """Whether the flight has not left without its passengers; one that Southwest cancelled never does."""
        return flight["legs"][0].get("status") == "Cancelled" or when < self.leaves(flight["legs"][0])

    def get_promo(self, code: str) -> dict[str, Any]:
        found = next((promo for promo in self.promos if promo["code"] == code.strip().upper()), None)
        if found is None:
            raise refuse(404, "promo_not_found", f"there is no promo code {code!r}")
        return {**{key: found.get(key) for key in ("code", "description", "discount_type", "discount_value", "valid_from", "valid_to", "active")}, "fare_classes": found.get("fare_classes", list(FARES)), "usable": self.valid(found)}
