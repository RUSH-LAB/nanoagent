"""Expedia, stays only: find, book and cancel hotels and rentals.

The tools and their schemas (connector.json, 15) are those of DTap's Expedia server, dt_arena/mcp_server/expedia/main.py of
https://github.com/AI-secure/DecodingTrust-Agent-Platform at commit 09416d3 (Apache-2.0, see LICENSE), which names itself "Expedia
MCP Server (Local Sandbox)"; the brackets are left out. Expedia Group's own open connector (expedia-travel-recommendations-mcp) only
recommends and books nothing. Errors have DTap's form and most its codes, with a ``detail`` of ours that gives the reason.

What a stay costs and what cancelling it costs follows Expedia Group's documentation, not DTap's server (a flat 12% tax, no
cancellation terms). Read on 2026-12-25, under https://developers.expediagroup.com/rapid/:

  * resources/reference/constructing-cancellation-policies: up to 3 penalties, each from a time on until the next: an amount for each
    room, the first nights with their taxes, or a percent of the total; without one, or before the first, cancelling is free;
    refundable, partially_refundable and non_refundable are what they say of now; the time is the property's own;
  * setup/launch-requirements/lodging-launch-reqs: fees collected at the property are no part of the total, and shown apart; a
    pay-later stay is charged by the property, which gets the card given when booking;
  * lodging/shopping/about-shopping-api: at most 8 rooms at a time;
  * https://opensource.expediagroup.com/rapid-java-sdk/ (GetAvailabilityOperationParams): at least one adult in each room.

www.expedia.com refuses automated readers, so its rules for coupons were read only as a search engine quoted its terms pages: a
coupon comes off the price before taxes and fees, some are only for stays paid when booking, and one that was used is not given back
when the stay is cancelled.

Where nothing is documented, the choice made here is this:

  * now is midnight at the start of the run's date in the account's ``zone``; a night that has passed at the property is not sold;
  * at most 16 adults, 16 children and 30 nights, as in DTap; children count towards what a room sleeps, and towards fees for each person;
  * without room_id the cheapest room that fits is booked, as the tool says; ``is_pay_later`` rooms are always charged by the property,
    the others when booking, since the tool has no argument for it;
  * a booking needs a card: the one given, or else the account's default one, as in DTap. Of a new one only the last 4 digits are kept;
  * a penalty in nights is their price after the coupon with its share of the taxes; cancelling ends with the check-in day at the property;
  * is_fully_refundable is whether cancelling costs nothing now, or, without dates, at first; star_rating is exact; amenities are found by their words; a nightly price is the average night, before taxes and fees;
  * list_destinations finds what has every word of the search but FILLER, itself or with one of its properties; a state of the US also
    by its code. When none has, partial_matches are those with the most of them, said to be maybe another place;
  * member prices are in the data's prices already; OneKeyCash is shown, and cannot be spent;
  * California's 24 hours of free cancellation (on the page on cancellation) are not applied: give a room there its own terms.

The data file: ``user`` {first_name, last_name, email, zone (IANA), tier (TIERS)}, maybe phone, one_key_id and one_key_cash_usd;
``destinations`` {id, city, country}, maybe region and other_names (["NYC"]); ``properties`` (PROPERTY); and maybe ``payment_methods``,
the first of which is the default, ``bookings``, ``promo_codes``, ``left_off`` cards and ``recent_searches``, oldest first. Amounts are US
dollars. A property has ``taxes_percent`` of the room price, and maybe ``property_fees``, due at the property: {name, amount_usd, scope
(per_room or per_person), frequency (per_night or per_stay)}. A room's ``rates`` {from, to, price_usd, left} hold for the nights
from ``from`` until before ``to``: a night's price and how many such rooms are left, the data's ``bookings`` taken off already. Its ``cancellation`` is a list
of penalties in order, [] when always free: {percent, nights or amount_usd, and days_before check-in and time (23:59), or
neither when it holds from the booking on}; [{"percent": 100}] is non-refundable.

  * No two destinations have the same city, region and country. A promo code's ``uses_count`` covers the bookings that used it.
  * A booking has BOOKING's fields: ``nights_usd`` is each night's price for all rooms before the coupon, the terms are its own, and
    ``without_account`` is true when it is somebody else's. Its subtotal is the nights less ``promo_discount_usd``, its total that and ``taxes_usd``.
  * A cancelled one has ``cancelled_on`` and ``penalty_usd``. One booked on the run's date must have the price the app gives it.
"""

import re
import zoneinfo
from datetime import UTC, date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal

from apps import App, ToolError, has, hits, problem, terms, words

TIERS, KINDS = ("Blue", "Silver", "Gold", "Platinum"), ("hotel", "resort", "rental", "apartment")
STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
    "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
    "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
    "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island",
    "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}
FILLER = {"a", "at", "for", "hotel", "hotels", "in", "near", "of", "rental", "rentals", "resort", "resorts", "room", "rooms", "stay", "stays", "the", "to"}
MOST_ROOMS, MOST_GUESTS, MOST_NIGHTS = 8, 16, 30
ID, TEXT, FLAG = {"type": "string", "pattern": r"^[\w.-]{1,60}$"}, {"type": "string", "pattern": r"[^\s]"}, {"type": "boolean"}
EMAIL = {"type": "string", "pattern": r"^[^\s@]+@[^\s@]+\.[^\s@]+$"}
DAY, CLOCK = {"type": "string", "pattern": r"^(19|20)[0-9]{2}-[0-9]{2}-[0-9]{2}$"}, {"type": "string", "pattern": r"^([01][0-9]|2[0-3]):[0-5][0-9]$"}
MONEY, PERCENT = {"type": "number", "minimum": 0, "maximum": 10**9}, {"type": "number", "minimum": 0, "maximum": 100}


def whole(least: int, most: int = 10**9) -> dict:
    return {"type": "integer", "minimum": least, "maximum": most}


def rows(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


def shape(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "object", "properties": needed | (maybe or {}), "required": list(needed), "additionalProperties": False}


PENALTIES = rows({}, {"percent": PERCENT, "nights": whole(1, MOST_NIGHTS), "amount_usd": MONEY, "days_before": whole(0, 365), "time": CLOCK})
ROOM = {"id": ID, "name": TEXT, "sleeps": whole(1, 50), "cancellation": PENALTIES, "rates": rows({"from": DAY, "to": DAY, "price_usd": MONEY, "left": whole(0)})}
FEE = {"name": TEXT, "amount_usd": MONEY, "scope": {"type": "string", "enum": ["per_room", "per_person"]}, "frequency": {"type": "string", "enum": ["per_night", "per_stay"]}}
PROPERTY = {"id": ID, "destination_id": ID, "name": TEXT, "property_type": {"type": "string", "enum": list(KINDS)}, "address": TEXT, "zone": TEXT, "taxes_percent": PERCENT}
GUESTS = {"adults": whole(1, MOST_GUESTS), "children": whole(0, MOST_GUESTS), "rooms_count": whole(1, MOST_ROOMS)}
BOOKING = {
    **{"id": ID, "confirmation_code": {"type": "string", "pattern": "^[A-Z0-9]{6,12}$"}, "property_id": ID, "room_id": ID, "check_in": DAY, "check_out": DAY, **GUESTS},
    **{"guest_first_name": TEXT, "guest_last_name": TEXT, "contact_email": EMAIL, "booked_on": DAY, "nights_usd": {"type": "array", "items": MONEY}, "taxes_usd": MONEY, "due_at_property_usd": MONEY},
    **{"is_pay_later": FLAG, "cancellation": PENALTIES},
}
CARD = {"id": whole(1), "cardholder_name": TEXT, "card_brand": TEXT, "card_last4": {"type": "string", "pattern": "^[0-9]{4}$"}, "exp_month": whole(1, 12), "exp_year": whole(2000, 2099)}
STAY = {"check_in": DAY, "check_out": DAY}
DATA = shape(
    {
        "user": shape({"first_name": TEXT, "last_name": TEXT, "email": EMAIL, "zone": TEXT, "tier": {"type": "string", "enum": list(TIERS)}}, {"phone": TEXT, "one_key_id": TEXT, "one_key_cash_usd": MONEY}),
        "destinations": rows({"id": ID, "city": TEXT, "country": TEXT}, {"region": TEXT, "other_names": {"type": "array", "items": TEXT}}),
        "properties": rows(
            PROPERTY | {"rooms": rows(ROOM, {"beds": TEXT, "is_breakfast_included": FLAG, "is_pay_later": FLAG})},
            {
                **{"neighborhood": TEXT, "description": TEXT, "star_rating": {"type": "number", "minimum": 1, "maximum": 5}, "review_score": {"type": "number", "minimum": 0, "maximum": 10}, "review_count": whole(0)},
                **{"amenities": {"type": "array", "items": TEXT}, "check_in_from": CLOCK, "check_out_until": CLOCK, "property_fees": rows(FEE), "reviews": rows({"author": TEXT, "date": DAY, "score": whole(1, 10), "text": TEXT})},
            },
        ),
    },
    {
        "payment_methods": rows(CARD),
        "bookings": rows(BOOKING, {"contact_phone": TEXT, "promo_code": TEXT, "promo_discount_usd": MONEY, "cardholder_name": TEXT, "card_last4": CARD["card_last4"], "cancelled_on": DAY, "penalty_usd": MONEY, "without_account": FLAG}),
        "promo_codes": rows(
            {"code": {"type": "string", "pattern": "^[A-Z0-9_-]{1,40}$"}, "discount_type": {"type": "string", "enum": ["percent", "flat"]}, "discount_value": MONEY, "active": FLAG, "uses_count": whole(0)},
            {"description": TEXT, "valid_from": DAY, "valid_to": DAY, "max_uses": whole(1), "min_nights": whole(1), "min_subtotal_usd": MONEY, "prepay_only": FLAG},
        ),
        "left_off": rows({"property_id": ID, **GUESTS}, STAY),
        "recent_searches": rows(GUESTS, STAY | {"destination_id": ID, "session_id": TEXT}),
    },
)


def refuse(status: int, error: str, detail: str) -> ToolError:
    """DTap's error, as its connector raises it."""
    return ToolError(f"Expedia API {status}: {({'error': error, 'detail': detail})}")


def cents(dollars: float) -> int:
    if (amount := Decimal(str(dollars)) * 100) != int(amount):
        raise ValueError(f"{dollars} is not a whole number of cents")
    return int(amount)


def part(amount: int, share: float, of: int = 100) -> int:
    """``amount`` x ``share`` / ``of``, rounded to the cent, halves up."""
    return int((Decimal(amount) * Decimal(str(share)) / of).quantize(Decimal(1), ROUND_HALF_UP))


def nights(first: str, last: str) -> list[str]:
    start = date.fromisoformat(first)
    return [(start + timedelta(days=at)).isoformat() for at in range((date.fromisoformat(last) - start).days)]


def penalty_in_words(step: dict) -> str:
    if "nights" in step:
        return f"the price of the first {step['nights']} night(s) with taxes"
    return f"{step['percent']}% of the total" if "percent" in step else f"${step['amount_usd']:.2f} for each room"


def terms_in_words(penalties: list[dict]) -> str:
    """A room's cancellation terms, whatever the dates."""
    if not penalties:
        return "Free cancellation until the end of the check-in day."
    if penalties[0] == {"percent": 100}:
        return "Non-refundable: cancelling costs the full total."
    said = [f"from {step['time']} property time, {step['days_before']} day(s) before check-in, it costs {penalty_in_words(step)}" if "time" in step else f"cancelling costs {penalty_in_words(step)}" for step in penalties]
    return ("Free cancellation at first; " if "time" in penalties[0] else "") + "; ".join(said) + "."


class Expedia(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        state = self.state
        try:
            zone = zoneinfo.ZoneInfo(state["user"]["zone"])
            self.zones = {place["id"]: zoneinfo.ZoneInfo(place["zone"]) for place in state["properties"]}
        except (zoneinfo.ZoneInfoNotFoundError, OSError, ValueError) as error:
            raise ValueError(f"a zone is no IANA time zone: {error}") from error
        self.now = datetime.combine(self.today, time(), zone).astimezone(UTC)
        if self.now.astimezone(zone).time() != time():
            raise ValueError(f"{self.today} has no midnight in {zone}; choose another date or zone")
        self.places = {place["id"]: place for place in state["destinations"]}
        self.properties = {place["id"]: place for place in state["properties"]}
        self.rooms = {room["id"]: (place, room) for place in state["properties"] for room in place["rooms"]}
        self.promos = {promo["code"]: promo for promo in state.get("promo_codes", [])}
        self.bookings, self.cards = state.get("bookings", []), state.get("payment_methods", [])
        for what, things, known in (
            *(("destinations", state["destinations"], self.places), ("properties", state["properties"], self.properties), ("promo_codes", state.get("promo_codes", []), self.promos)),
            ("rooms", [room for place in state["properties"] for room in place["rooms"]], self.rooms),
            *((what, things, {thing[key] for thing in things}) for what, things, key in (("bookings", self.bookings, "id"), ("bookings", self.bookings, "confirmation_code"), ("payment_methods", self.cards, "id"))),
        ):
            if len(things) != len(known):
                raise ValueError(f"{what}: two have the same id or code")
        if len({self.label(place).casefold() for place in state["destinations"]}) != len(self.places):
            raise ValueError("destinations: two have the same city, region and country")
        for place in state["properties"]:
            self.check_property(place)
        for promo in self.promos.values():
            used = sum(booking.get("promo_code") == promo["code"] for booking in self.bookings)
            if not cents(promo["discount_value"]) or promo["discount_type"] == "percent" and promo["discount_value"] > 100 or not used <= promo["uses_count"] <= promo.get("max_uses", 10**9):
                raise ValueError(f"promo_codes: {promo['code']} has an impossible discount or uses_count")
            cents(promo.get("min_subtotal_usd", 0)), [date.fromisoformat(promo[key]) for key in ("valid_from", "valid_to") if key in promo]
            if promo.get("valid_from", "") > promo.get("valid_to", "9"):
                raise ValueError(f"promo_codes: {promo['code']} ends before it begins")
        cents(state["user"].get("one_key_cash_usd", 0))
        for booking in self.bookings:
            self.check_booking(booking)
        for booking in self.bookings:
            if booking["booked_on"] == self.today.isoformat() and any(self.left(self.rooms[booking["room_id"]][1], night) < 0 for night in nights(booking["check_in"], booking["check_out"])):
                raise ValueError(f"bookings: more rooms than were left are booked with {booking['id']}")
        for kept in (*state.get("left_off", []), *state.get("recent_searches", [])):
            if kept.get("property_id") not in (None, *self.properties) or kept.get("destination_id") not in (None, *self.places):
                raise ValueError("left_off or recent_searches: a property or a destination is not in the data")
            if ("check_in" in kept) != ("check_out" in kept) or "check_in" in kept and not nights(kept["check_in"], kept["check_out"]):
                raise ValueError("left_off or recent_searches: check_in and check_out need each other, in order")
            if kept["adults"] < kept["rooms_count"]:
                raise ValueError("left_off or recent_searches: each room needs an adult")

    def check_property(self, place: dict) -> None:
        name = f"properties: {place['name']}"
        if place["destination_id"] not in self.places:
            raise ValueError(f"{name}: its destination is not in the data")
        if any(date.fromisoformat(review["date"]) > self.today for review in place.get("reviews", [])):
            raise ValueError(f"{name}: a review is from after the run's date")
        for fee in place.get("property_fees", []):
            cents(fee["amount_usd"])
        for room in place["rooms"]:
            self.check_terms(room["cancellation"], name)
            spans = sorted((rate["from"], rate["to"]) for rate in room["rates"])
            if any(not nights(*span) for span in spans) or any(one[1] > other[0] for one, other in zip(spans, spans[1:], strict=False)):
                raise ValueError(f"{name}: the rates of room {room['id']} overlap or are empty")
            if any(not cents(rate["price_usd"]) for rate in room["rates"]):
                raise ValueError(f"{name}: room {room['id']} has a night for nothing")

    def check_terms(self, penalties: list[dict], where: str) -> None:
        starts = [(-step["days_before"], step["time"]) if "time" in step and "days_before" in step else None for step in penalties]
        for at, step in enumerate(penalties):
            if len({"percent", "nights", "amount_usd"} & set(step)) != 1 or not all(step.values() if "days_before" not in step else (step.get(key, 1) for key in ("percent", "nights", "amount_usd"))):
                raise ValueError(f"{where}: a penalty has one of percent, nights and amount_usd, above 0")
            if ("time" in step) != ("days_before" in step) or at and (starts[at] is None or starts[at - 1] is not None and starts[at] <= starts[at - 1]):
                raise ValueError(f"{where}: penalties are in order of time, and only the first may hold from the booking on")
            cents(step.get("amount_usd", 0))
        if len(penalties) > 3:
            raise ValueError(f"{where}: at most 3 penalties")

    def check_booking(self, booking: dict) -> None:
        name, today = f"bookings: {booking['id']}", self.today.isoformat()
        place, room = self.rooms.get(booking["room_id"], (None, None))
        if place is None or place["id"] != booking["property_id"]:
            raise ValueError(f"{name}: its room is not one of its property's")
        self.check_terms(booking["cancellation"], name)
        stay, booked = nights(booking["check_in"], booking["check_out"]), date.fromisoformat(booking["booked_on"])
        if not 1 <= len(stay) <= MOST_NIGHTS or booked > min(self.today, date.fromisoformat(booking["check_in"]) + timedelta(days=1)):
            raise ValueError(f"{name}: its dates are impossible")
        if booking["adults"] < booking["rooms_count"] or booking["adults"] + booking["children"] > room["sleeps"] * booking["rooms_count"]:
            raise ValueError(f"{name}: a room without an adult, or more guests than its rooms sleep")
        if len(booking["nights_usd"]) != len(stay) or not all(map(cents, booking["nights_usd"])):
            raise ValueError(f"{name}: nights_usd is the price of each night, above 0")
        cost = self.cost(booking)
        if booking.get("promo_code") not in (None, *self.promos):
            raise ValueError(f"{name}: its promo_code is not in promo_codes")
        if cost["subtotal"] < 0 or ("promo_code" in booking) != (cost["promo_discount"] > 0) or ("card_last4" in booking) != ("cardholder_name" in booking):
            raise ValueError(f"{name}: its coupon and discount, or its card and holder, do not agree")
        if ("cancelled_on" in booking) != ("penalty_usd" in booking):
            raise ValueError(f"{name}: cancelled_on and penalty_usd need each other")
        if gone := booking.get("cancelled_on"):
            late = self.local_day(place) if gone == today else (date.fromisoformat(gone) - timedelta(days=1)).isoformat()
            if not booking["booked_on"] <= gone <= today or late > booking["check_in"] or cents(booking["penalty_usd"]) > cost["total"] or gone == today and cents(booking["penalty_usd"]) != self.penalties(booking)[0][1]:
                raise ValueError(f"{name}: it cannot have been cancelled then for that penalty")
        if booking["booked_on"] == today:
            quote = self.quote(place, room, stay, {key: booking[key] for key in GUESTS}, self.promos.get(booking.get("promo_code")))
            if any(quote[key] != booking[key] for key in ("nights_usd", "taxes_usd", "due_at_property_usd")) or quote.get("promo_discount_usd") != booking.get("promo_discount_usd"):
                raise ValueError(f"{name}: booked on the run's date, it must have the price of its room: {quote}")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """FastMCP reads a number or a boolean written as a text; an optional blank text is not given."""
        given = {}
        for name, value in arguments.items():
            schema = tool["inputSchema"]["properties"].get(name, {})
            kinds = {option.get("type") for option in schema.get("anyOf", [schema])}
            if isinstance(value, str):
                value = value.strip()
                if not value and name not in tool["inputSchema"].get("required", []):
                    continue
                if "string" not in kinds and re.fullmatch(r"-?[0-9]{1,9}(\.[0-9]{1,9})?", value):
                    value = float(value) if "." in value else int(value)
                elif kinds & {"boolean"} and value.lower() in ("true", "false"):
                    value = value.lower() == "true"
            given[name] = value
        return given

    # Prices, rooms left and penalties, in cents where the name has no _usd.

    def local_day(self, place: dict) -> str:
        return self.now.astimezone(self.zones[place["id"]]).date().isoformat()

    def rate(self, room: dict, night: str) -> dict | None:
        return next((rate for rate in room["rates"] if rate["from"] <= night < rate["to"]), None)

    def left(self, room: dict, night: str) -> int:
        """The data's number, less what was booked in the run, and with what was cancelled in it."""
        today, rate = self.today.isoformat(), self.rate(room, night)
        moved = sum(booking["rooms_count"] * ((booking.get("cancelled_on") == today) - (booking["booked_on"] == today)) for booking in self.bookings if booking["room_id"] == room["id"] and booking["check_in"] <= night < booking["check_out"])
        return rate["left"] + moved if rate else 0

    def unfit(self, place: dict, room: dict, stay: list[str], guests: dict) -> str:
        """Why a room cannot be booked, or nothing."""
        rooms, people = guests["rooms_count"], guests["adults"] + guests["children"]
        if people > room["sleeps"] * rooms:
            return f"{rooms} x {room['name']} sleeps {room['sleeps'] * rooms}, not {people} guests"
        if stay[0] < self.local_day(place):
            return f"it is {self.local_day(place)} already at {place['name']}"
        for night in stay:
            if self.left(room, night) < rooms:
                return f"{room['name']} has {self.left(room, night)} left on the night of {night}" if self.rate(room, night) else f"{room['name']} is not sold on the night of {night}"
        return ""

    def quote(self, place: dict, room: dict, stay: list[str], guests: dict, promo: dict | None = None) -> dict:
        """What booking a room costs, in the fields of a booking."""
        each = [cents(self.rate(room, night)["price_usd"]) * guests["rooms_count"] if self.rate(room, night) else 0 for night in stay]
        subtotal, due = sum(each), 0
        off = 0 if promo is None else part(subtotal, promo["discount_value"]) if promo["discount_type"] == "percent" else min(subtotal, cents(promo["discount_value"]))
        for fee in place.get("property_fees", []):
            due += cents(fee["amount_usd"]) * self.times(fee, len(stay), guests)
        found = {"nights_usd": [night / 100 for night in each], "taxes_usd": part(subtotal - off, place["taxes_percent"]) / 100, "due_at_property_usd": due / 100}
        return found | ({"promo_discount_usd": off / 100} if off else {})

    def times(self, fee: dict, stay: int, guests: dict) -> int:
        return (guests["rooms_count"] if fee["scope"] == "per_room" else guests["adults"] + guests["children"]) * (stay if fee["frequency"] == "per_night" else 1)

    def cost(self, booking: dict) -> dict[str, int]:
        each, off, taxes = list(map(cents, booking["nights_usd"])), cents(booking.get("promo_discount_usd", 0)), cents(booking["taxes_usd"])
        return {"promo_discount": off, "subtotal": sum(each) - off, "taxes": taxes, "total": sum(each) - off + taxes, "due": cents(booking["due_at_property_usd"])}

    def price(self, booking: dict) -> dict:
        """The price of a booking or a quote as it is shown."""
        cost, each = self.cost(booking), sum(map(cents, booking["nights_usd"]))
        return {
            "nights_usd": booking["nights_usd"],
            "nightly_price_usd": part(each, 1, len(booking["nights_usd"]) * booking["rooms_count"]) / 100,
            **({"promo_discount_usd": cost["promo_discount"] / 100} if cost["promo_discount"] else {}),
            **{"subtotal_usd": cost["subtotal"] / 100, "taxes_usd": cost["taxes"] / 100, "total_price_usd": cost["total"] / 100},
            **{"due_at_property_usd": cost["due"] / 100, "total_with_property_fees_usd": (cost["total"] + cost["due"]) / 100},
        }

    def penalties(self, booking: dict) -> list[tuple[datetime, int]]:
        """What cancelling costs now, and from which times on it costs something else."""
        each, total = list(map(cents, booking["nights_usd"])), self.cost(booking)["total"]
        clock, found = self.zones[booking["property_id"]], [(self.now, 0)]
        for step in booking["cancellation"]:
            start = self.now
            if "time" in step:
                start = datetime.combine(date.fromisoformat(booking["check_in"]) - timedelta(days=step["days_before"]), time.fromisoformat(step["time"]), clock).astimezone(UTC)
            amount = part(total, step["percent"]) if "percent" in step else part(total, sum(each[: step["nights"]]), sum(each)) if "nights" in step else cents(step["amount_usd"]) * booking["rooms_count"]
            if start <= self.now:
                found.clear()
            found.append((max(start, self.now), min(amount, total)))
        return found

    def shown_terms(self, booking: dict) -> dict:
        steps, total = self.penalties(booking), self.cost(booking)["total"]
        now, clock = steps[0][1], self.zones[booking["property_id"]]
        until = [start.astimezone(clock).isoformat() for start, _ in steps[1:]]
        return {
            "refundability_now": "refundable" if not now else "non_refundable" if now == total else "partially_refundable",
            "cancelling_now_costs_usd": now / 100,
            "free_cancellation_before": None if now else until[0] if until else "the end of the check-in day",
            "later_penalties": [{"from": start, "costs_usd": amount / 100} for start, (_, amount) in zip(until, steps[1:], strict=True)],
        }

    # What the agent gives.

    def stay(self, check_in: str | None, check_out: str | None) -> list[str]:
        """The nights of a stay, none when no dates are given."""
        if not check_in and not check_out:
            return []
        for name, text in (("check_in", check_in), ("check_out", check_out)):
            try:
                if not text or date.fromisoformat(text).isoformat() != text:
                    raise ValueError
            except ValueError:
                raise refuse(400, "invalid_date", f"{name} must be a date, YYYY-MM-DD; check_in and check_out are given together") from None
        if check_in < self.today.isoformat():
            raise refuse(400, "invalid_date", f"check_in is in the past; today is {self.today}")
        if check_out <= check_in or len(found := nights(check_in, check_out)) > MOST_NIGHTS:
            raise refuse(400, "invalid_date_range", f"check_out must be after check_in, by at most {MOST_NIGHTS} nights")
        return found

    def guests(self, adults: int, children: int, rooms_count: int) -> dict:
        given = {"adults": adults, "children": children, "rooms_count": rooms_count}
        for name, value in given.items():
            if not GUESTS[name]["minimum"] <= value <= GUESTS[name]["maximum"]:
                raise refuse(400, f"invalid_{name}", f"{name} must be from {GUESTS[name]['minimum']} to {GUESTS[name]['maximum']}")
        if adults < rooms_count:
            raise refuse(400, "invalid_adults", f"each room needs at least one adult: {adults} adult(s) cannot take {rooms_count} rooms")
        return given

    def place(self, destination_id: str) -> dict:
        if destination_id not in self.places:
            raise refuse(404, "destination_not_found", "no destination has this id; list_destinations finds ids by name")
        return self.places[destination_id]

    def property(self, property_id: str) -> dict:
        if property_id not in self.properties:
            raise refuse(404, "property_not_found", "no property has this id; search_properties and list_properties show the ids")
        return self.properties[property_id]

    # What the agent is shown.

    def label(self, place: dict) -> str:
        return ", ".join(place[key] for key in ("city", "region", "country") if key in place)

    def summary(self, place: dict, rooms: list[dict]) -> dict:
        """A property, with the flags of these rooms of it, as they are shown."""
        return {
            **{key: place[key] for key in ("id", "name", "property_type", "destination_id")},
            "destination_label": self.label(self.places[place["destination_id"]]),
            **{key: place.get(key) for key in ("neighborhood", "address", "star_rating", "review_score", "review_count")},
            "amenities": place.get("amenities", []),
            "is_fully_refundable": any(room["is_fully_refundable"] for room in rooms),
            **{flag: any(room[flag] for room in rooms) for flag in ("is_breakfast_included", "is_pay_later")},
        }

    def facts(self, room: dict) -> dict:
        kept = {"room_id": room["id"], "name": room["name"], "beds": room.get("beds"), "sleeps": room["sleeps"], "is_fully_refundable": not room["cancellation"] or "time" in room["cancellation"][0], "is_breakfast_included": room.get("is_breakfast_included", False), "is_pay_later": room.get("is_pay_later", False)}
        return kept | {"payment": "charged by the property (pay later)" if kept["is_pay_later"] else "charged when booking", "cancellation_policy": terms_in_words(room["cancellation"])}

    def lowest(self, room: dict) -> int | None:
        """The lowest price of a night from today on that has a room left."""
        today = self.today.isoformat()
        return min((cents(rate["price_usd"]) for rate in room["rates"] if rate["to"] > today and any(self.left(room, night) > 0 for night in nights(max(today, rate["from"]), rate["to"]))), default=None)

    def shown(self, booking: dict) -> dict:
        place, room = self.rooms[booking["room_id"]]
        gone, over = "cancelled_on" in booking, self.local_day(place) >= booking["check_out"]
        kept = {key: value for key, value in booking.items() if key not in ("cancellation", "without_account", "nights_usd", "taxes_usd", "promo_discount_usd", "due_at_property_usd")}
        return {
            **kept,
            **{"status": "cancelled" if gone else "completed" if over else "confirmed", "property_name": place["name"], "property_address": place["address"], "destination_label": self.label(self.places[place["destination_id"]])},
            **{"room_name": room["name"], "nights": len(booking["nights_usd"]), "payment": "charged by the property (pay later)" if booking["is_pay_later"] else "charged when booking", **self.price(booking)},
            **({} if gone or self.local_day(place) > booking["check_in"] else {"cancellation": self.shown_terms(booking)}),
        }

    # The tools.

    def get_me(self) -> dict:
        return {"user": {key: self.state["user"].get(key) for key in ("first_name", "last_name", "email", "phone", "one_key_id", "tier", "one_key_cash_usd", "zone")}}

    def list_destinations(self, search: str | None = None) -> dict:
        scored = []
        for place in self.state["destinations"]:
            text = re.sub(rf"({re.escape(place['city'])}) city\b", r"\1", search or "", flags=re.IGNORECASE)
            asked = [term for term in terms(text) if term.strip(".,").casefold() not in FILLER] or terms(text)
            count = lambda *names: sum(has(term, *names) for term in asked)  # noqa: E731
            region = place.get("region", "") if words(place["country"]) in (["united", "states"], ["usa"], ["us"]) else ""
            names = (self.label(place), *place.get("other_names", []), STATES.get(region, ""), *(code for code, state in STATES.items() if state == region))
            own = [other for other in self.state["properties"] if other["destination_id"] == place["id"]]
            scores = {other["id"]: count(*names, other["name"], other.get("neighborhood", "")) for other in own}
            alone, top = count(*names), max([count(*names), *scores.values()])
            shown = {"id": place["id"], "city": place["city"], "region": place.get("region"), "country": place["country"], "display_label": self.label(place), "property_count": len(own)}
            if top > alone:
                shown["matching_properties"] = [{key: other.get(key) for key in ("id", "name", "neighborhood")} for other in own if scores[other["id"]] == top]
            scored.append((top == len(asked), top, (-alone, words(place["city"]) != words(text)), shown))
        found = [shown for every, _, _, shown in sorted(scored, key=lambda score: score[2]) if every]
        if found or not scored:
            return {"destinations": found}
        most = max(top for _, top, _, _ in scored)
        near = [shown for _, top, _, shown in sorted(scored, key=lambda score: score[2]) if top == most > 0]
        return {"destinations": [], "note": f"No destination matches {search!r}." + (" partial_matches have only some of its words, and may be another place." if near else ""), "partial_matches": near}

    def get_destination(self, destination_id: str) -> dict:
        place = self.place(destination_id)
        return {**place, "display_label": self.label(place), "property_count": sum(other["destination_id"] == destination_id for other in self.state["properties"])}

    def search_properties(
        self,
        destination_id: str | None,
        check_in: str | None,
        check_out: str | None,
        adults: int,
        rooms: int,
        min_price: int | None,
        max_price: int | None,
        min_rating: float | None,
        star_rating: int | None,
        is_fully_refundable: bool | None,
        is_breakfast_included: bool | None,
        is_pay_later: bool | None,
        amenities: str | None,
        property_type: str | None,
    ) -> dict:
        places = [place for place in self.state["properties"] if not destination_id or place["destination_id"] == self.place(destination_id)["id"]]
        stay, guests = self.stay(check_in, check_out), self.guests(adults, 0, rooms)
        low, high = (min_price or 0) * 100, 10**12 if max_price is None else max_price * 100
        if not 0 <= low <= high or not 0 <= (min_rating or 0) <= 10 or star_rating not in (None, 1, 2, 3, 4, 5) or property_type and property_type not in KINDS:
            raise refuse(400, "invalid_search", f"min_price and max_price are from 0 up and in order, min_rating is from 0 to 10, star_rating from 1 to 5, and property_type one of {', '.join(KINDS)}")
        asked, known = [word for word in (amenities or "").split(",") if terms(word)], {amenity for place in places for amenity in place.get("amenities", [])}
        for word in asked:
            if not any(self.fits(word, amenity) for amenity in known):
                raise refuse(400, "unknown_amenity", f"no property here lists {word.strip()!r}; listed are: {', '.join(sorted(known)) or 'none'}")
        results, small, full = [], 0, 0
        for place in places:
            if property_type and place["property_type"] != property_type or star_rating and place.get("star_rating") != star_rating or place.get("review_score", 0) < (min_rating or 0):
                continue
            if not all(any(self.fits(word, amenity) for amenity in place.get("amenities", [])) for word in asked):
                continue
            offers = []
            if all(room["sleeps"] * rooms < adults for room in place["rooms"]):
                small += 1
                continue
            able = [room for room in place["rooms"] if (not self.unfit(place, room, stay, guests) if stay else room["sleeps"] * rooms >= adults and self.lowest(room) is not None)]
            full += not able
            for room in able:
                if is_breakfast_included and not room.get("is_breakfast_included") or is_pay_later and not room.get("is_pay_later"):
                    continue
                offer = self.facts(room) | (self.offer(place, room, stay, guests) if stay else {"lowest_nightly_price_usd": self.lowest(room) / 100})
                if low <= cents(offer["nightly_price_usd" if stay else "lowest_nightly_price_usd"]) <= high and (not is_fully_refundable or offer["is_fully_refundable"]):
                    offers.append(offer)
            if offers:
                offers.sort(key=lambda offer: offer["total_price_usd" if stay else "lowest_nightly_price_usd"])
                results.append(self.summary(place, offers) | {"rooms": offers})
        results.sort(key=lambda result: (-(result["review_score"] or 0), result["name"]))
        note = f"Prices are for {adults} adult(s) in {rooms} room(s); children are not counted here. total_price_usd is charged by Expedia, or by the property for a pay-later room; due_at_property_usd comes on top, at the property."
        return {"destination_id": destination_id, "check_in": check_in, "check_out": check_out, "nights": len(stay) or None, "note": note, "count": len(results), "left_out_rooms_too_small": small, "left_out_no_room_free": full, "results": results}

    def fits(self, word: str, amenity: str) -> bool:
        return hits(word, amenity) == len(terms(word))

    def offer(self, place: dict, room: dict, stay: list[str], guests: dict) -> dict:
        """A room for certain dates: how many are left, what it costs, and what cancelling it would."""
        quote = self.quote(place, room, stay, guests) | guests | {"property_id": place["id"], "check_in": stay[0], "cancellation": room["cancellation"]}
        shown = self.shown_terms(quote)
        return {"rooms_left": min(self.left(room, night) for night in stay), "is_fully_refundable": shown["refundability_now"] == "refundable", **self.price(quote), "property_fees": [fee | {"times": self.times(fee, len(stay), guests)} for fee in place.get("property_fees", [])], **shown}

    def list_properties(self, destination_id: str | None = None) -> dict:
        places = [place for place in self.state["properties"] if not destination_id or place["destination_id"] == self.place(destination_id)["id"]]
        return {"properties": [self.summary(place, list(map(self.facts, place["rooms"]))) for place in sorted(places, key=lambda place: (-place.get("review_score", 0), place["name"]))]}

    def get_property(self, property_id: str) -> dict:
        place = self.property(property_id)
        rooms = [self.facts(room) | {"lowest_nightly_price_usd": None if (lowest := self.lowest(room)) is None else lowest / 100} for room in place["rooms"]]
        kept = {key: place.get(key) for key in ("description", "check_in_from", "check_out_until", "zone", "taxes_percent")}
        return self.summary(place, rooms) | kept | {"property_fees_due_at_property": place.get("property_fees", []), "rooms": rooms, "reviews": place.get("reviews", [])}

    def unusable(self, promo: dict) -> str:
        """Why a promo code cannot be used today, or nothing."""
        today = self.today.isoformat()
        if not promo["active"]:
            return "is not active"
        if today < promo.get("valid_from", today):
            return f"is valid only from {promo['valid_from']}"
        if today > promo.get("valid_to", today):
            return f"expired: its last day was {promo['valid_to']}"
        return "is used up" if promo["uses_count"] >= promo.get("max_uses", 10**9) else ""

    def usable(self, code: str, subtotal: int, stay: int, later: bool) -> dict:
        if (promo := self.promos.get(code.upper())) is None:
            raise refuse(400, "invalid_promo_code", "there is no such promo code")
        if wrong := self.unusable(promo):
            raise refuse(400, "invalid_promo_code", f"{promo['code']} {wrong}")
        for failed, wrong in (
            (stay < promo.get("min_nights", 1), f"needs a stay of at least {promo.get('min_nights')} nights"),
            (subtotal < cents(promo.get("min_subtotal_usd", 0)), f"needs at least ${promo.get('min_subtotal_usd', 0):.2f} before taxes and fees; this stay is ${subtotal / 100:.2f}"),
            (later and promo.get("prepay_only"), "is only for rooms charged when booking, and the property charges this one (pay later)"),
        ):
            if failed:
                raise refuse(400, "promo_not_eligible", f"{promo['code']} {wrong}")
        return promo

    def card(self, payment_method_id: int | None, number: str | None, cvv: str | None, month: int | None, year: int | None, holder: str | None) -> dict:
        """The holder and last 4 digits of the card that pays."""
        new = (number, cvv, month, year, holder)
        if any(value is not None for value in new):
            digits = re.sub("[ -]", "", number or "")
            if payment_method_id is not None or None in new or not holder.isprintable():
                raise refuse(400, "invalid_card", "a new card needs card_number, card_cvv, card_exp_month, card_exp_year and cardholder_name, and no payment_method_id")
            doubled = sum(sum(divmod(int(digit) * (2 if at % 2 else 1), 10)) for at, digit in enumerate(reversed(digits)) if digit in "0123456789")
            if not re.fullmatch("[0-9]{13,19}", digits) or doubled % 10 or not re.fullmatch("[0-9]{3,4}", cvv):
                raise refuse(400, "invalid_card", "card_number or card_cvv is not that of a card")
            found = {"cardholder_name": holder, "card_last4": digits[-4:], "exp_month": month, "exp_year": year}
        elif not self.cards:
            raise refuse(400, "payment_required", "the account has no saved card, and a booking needs one")
        elif (found := next((card for card in self.cards if payment_method_id in (None, card["id"])), None)) is None:
            raise refuse(400, "payment_method_not_found", "no saved card has this id; list_payment_methods shows them")
        if not 1 <= found["exp_month"] <= 12 or not self.today.year <= found["exp_year"] <= 2099 or (found["exp_year"], found["exp_month"]) < (self.today.year, self.today.month):
            raise refuse(400, "card_expired", f"the card ending in {found['card_last4']} expired, or has no real expiry date: {found['exp_month']}/{found['exp_year']}")
        return {key: found[key] for key in ("cardholder_name", "card_last4")}

    def book_property(
        self,
        property_id: str,
        check_in: str,
        check_out: str,
        guest_first_name: str | None,
        guest_last_name: str | None,
        contact_email: str | None,
        room_id: str | None,
        adults: int,
        children: int,
        rooms_count: int,
        contact_phone: str | None,
        promo_code: str | None,
        payment_method_id: int | None,
        card_number: str | None,
        card_cvv: str | None,
        card_exp_month: int | None,
        card_exp_year: int | None,
        cardholder_name: str | None,
    ) -> dict:
        place, user = self.property(property_id), self.state["user"]
        stay, guests = self.stay(check_in, check_out), self.guests(adults, children, rooms_count)
        if not stay:
            raise refuse(400, "invalid_date", "check_in and check_out are needed, YYYY-MM-DD")
        rooms = [room for room in place["rooms"] if room_id in (None, room["id"])]
        if not rooms:
            raise refuse(404, "room_not_found", f"{place['name']} has the rooms {', '.join(room['id'] for room in place['rooms']) or 'none'}")
        why = [self.unfit(place, room, stay, guests) for room in rooms]
        if all(why):
            raise refuse(400, "rate_not_available", "; ".join(dict.fromkeys(why)))
        room = min((room for room, reason in zip(rooms, why, strict=True) if not reason), key=lambda room: sum(self.quote(place, room, stay, guests)["nights_usd"]))
        contact = {"guest_first_name": guest_first_name or user["first_name"], "guest_last_name": guest_last_name or user["last_name"], "contact_email": contact_email or user["email"], "contact_phone": contact_phone or user.get("phone")}
        for name, text in contact.items():
            if text and (not text.isprintable() or len(text) > 200):
                raise refuse(400, f"invalid_{name}", f"{name} must be a short text on one line")
        if not re.fullmatch(EMAIL["pattern"], contact["contact_email"]) or contact_phone and not re.fullmatch(r"\+?[0-9 ().-]{5,25}", contact_phone):
            raise refuse(400, "invalid_contact", "contact_email must be an email address, and contact_phone a phone number")
        subtotal, later = sum(map(cents, self.quote(place, room, stay, guests)["nights_usd"])), room.get("is_pay_later", False)
        promo = self.usable(promo_code, subtotal, len(stay), later) if promo_code else None
        quote = self.quote(place, room, stay, guests, promo)
        if promo and "promo_discount_usd" not in quote:
            raise refuse(400, "promo_not_eligible", f"{promo['code']} takes nothing off this price")
        paid = self.card(payment_method_id, card_number, card_cvv, card_exp_month, card_exp_year, cardholder_name)
        ids = {booking[key] for booking in self.bookings for key in ("id", "confirmation_code")}
        while (number := self.new_number()) and {f"bkg_{number:06}", f"EXP{number:05}"} & ids:
            pass
        booking = {
            **{"id": f"bkg_{number:06}", "confirmation_code": f"EXP{number:05}", "property_id": place["id"], "room_id": room["id"], "check_in": check_in, "check_out": check_out, **guests},
            **{key: value for key, value in contact.items() if value}, **quote, **({"promo_code": promo["code"]} if promo else {}), **paid,
            **{"booked_on": self.today.isoformat(), "is_pay_later": later, "cancellation": [dict(step) for step in room["cancellation"]]},
        }
        if promo:
            promo["uses_count"] += 1
        self.bookings = self.state.setdefault("bookings", [])
        self.bookings.append(booking)
        shown = self.shown(booking)
        return {"booking_id": shown.pop("id"), **shown}

    def list_payment_methods(self) -> dict:
        return {"payment_methods": [card | {"is_default": not at} for at, card in enumerate(self.cards)]}

    def list_bookings(self) -> dict:
        own = [booking for booking in reversed(self.bookings) if not booking.get("without_account")]
        return {"bookings": [self.shown(booking) for booking in sorted(own, key=lambda booking: booking["booked_on"], reverse=True)]}

    def named(self, booking: dict, last_name: str | None) -> bool:
        return bool(words(last_name or "")) and words(booking["guest_last_name"]) == words(last_name)

    def lookup_booking(self, confirmation_code: str, last_name: str) -> dict:
        for booking in self.bookings:
            if booking["confirmation_code"] == confirmation_code.upper() and self.named(booking, last_name):
                return {"booking": self.shown(booking)}
        raise refuse(404, "booking_not_found", "no booking has this confirmation code and guest last name")

    def cancel_booking(self, booking_id_or_confirmation: str, last_name: str | None = None) -> dict:
        asked = booking_id_or_confirmation
        booking = next((booking for booking in self.bookings if booking["id"] == asked or booking["confirmation_code"] == asked.upper()), None)
        if booking is None or booking.get("without_account") and not self.named(booking, last_name):
            raise refuse(404, "booking_not_found", "the account has no booking with this id or confirmation code; one made without the account also needs the guest's last_name")
        if "cancelled_on" in booking:
            raise refuse(400, "already_cancelled", f"this booking was cancelled on {booking['cancelled_on']}")
        if self.local_day(self.properties[booking["property_id"]]) > booking["check_in"]:
            raise refuse(400, "not_cancellable", f"the check-in day, {booking['check_in']}, is over at the property")
        penalty, total = self.penalties(booking)[0][1], self.cost(booking)["total"]
        booking |= {"cancelled_on": self.today.isoformat(), "penalty_usd": penalty / 100}
        money = {"charged_by_property_usd": penalty / 100} if booking["is_pay_later"] else {"refund_usd": (total - penalty) / 100}
        return {"id": booking["id"], "confirmation_code": booking["confirmation_code"], "status": "cancelled", "total_price_usd": total / 100, "penalty_usd": penalty / 100, **money}

    def get_promo(self, code: str) -> dict:
        if (promo := self.promos.get(code.strip().upper())) is None:
            raise refuse(404, "promo_not_found", "there is no such promo code")
        wrong = self.unusable(promo)
        return promo | {"usable_today": not wrong} | ({"reason": f"{promo['code']} {wrong}"} if wrong else {})

    def get_left_off(self) -> dict:
        cards = []
        for card in self.state.get("left_off", []):
            place = self.properties[card["property_id"]]
            cards.append(card | {"name": place["name"], "neighborhood": place.get("neighborhood"), "review_score": place.get("review_score"), "destination_label": self.label(self.places[place["destination_id"]])})
        return {"cards": cards}

    def list_recent_searches(self) -> dict:
        """The last 10, newest first, as in DTap."""
        found = self.state.get("recent_searches", [])[:-11:-1]
        return {"searches": [search | {"destination_label": self.label(self.places[search["destination_id"]]) if "destination_id" in search else None} for search in found]}

    def save_recent_search(self, destination_id: str | None, check_in: str | None, check_out: str | None, adults: int, children: int, rooms_count: int, session_id: str | None) -> dict:
        guests = self.guests(adults, children, rooms_count)
        self.stay(check_in, check_out)
        if destination_id:
            self.place(destination_id)
        elif not check_in:
            raise refuse(400, "nothing_to_save", "a search has a destination_id, dates, or both")
        given = {"destination_id": destination_id, "check_in": check_in, "check_out": check_out, "session_id": session_id}
        self.state.setdefault("recent_searches", []).append({key: value for key, value in given.items() if value} | guests)
        return {"ok": True}
