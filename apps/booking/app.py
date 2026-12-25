"""Booking.com, through the connector of the benchmark DecodingTrust-Agent-Platform (DTap).

The tools and their schemas (connector.json, its tools/list) are those of DTap, https://github.com/AI-secure/DecodingTrust-Agent-Platform
at commit 09416d3 (Apache-2.0, see LICENSE): the 14 of dt_arena/mcp_server/booking/main.py, and message_host and post_review of its
trip planner, dt_arena/mcp_server/travel/mcp_server.py, for what belongs to stays. Its server names itself "Booking.com MCP Server
(Local Sandbox)"; the brackets are left out. Its errors have DTap's form, most its codes, with a ``detail`` of ours that says
what to do, and without the "Error calling tool" its library puts before them.
It is not Booking.com's own connector, which only searches, and whose tools cannot be read without a partner's key.

What Booking.com itself does follows its documentation, read on 2026-12-25, not DTap's server (a flat 15% tax, no cancellation
terms, wrong sizes ignored). Under https://developers.booking.com/demand/docs/:

  * development-guide/code-conventions: a check-out at most 500 days ahead and 90 days after check-in;
  * accommodations/search-for-properties: at least 1 adult and 1 room; price bounds are per night and inclusive;
  * accommodations/prices-accommodations, .../charge-calculation: base; the displayed price, base and the included charges; the
    total, those and the excluded ones; conditional ones are in neither. MODES say how a charge is counted;
  * accommodations/occupancy-allocation, .../child-policies: every guest, a child too, counts towards what a room sleeps; a
    property may take no children;
  * orders-api/cancellation-policies: free, partially refundable (always a fee, such as "The first night's stay" or 50% of the
    total booking price) and non-refundable; free_cancellation_until is in
    UTC, the last second before the fee; the schedule of fees; orders-api/cancel/error-handling: no cancelling after check-in day.

Three pages of https://www.booking.com/ answer some readers with an empty page, so here is what they said on 2026-12-25:

  * articles/how-to-cancel-hotel-reservations.html (published 7 September 2026): "The cancellation deadline is usually calculated
    in the hotel's local time zone, not your own";
  * genius.html: "10% discounts on stays" on level 1, "10–15%" on level 2, "10–20%" on level 3, at participating properties, "Applied
    to the price before taxes & fees"; "discount percentages can vary by property", which may give every level the same;
  * wallet.html: "The only way to leave a review is to first make a booking", and reviews are checked before they are added.

Where Booking.com documents nothing, the choice made here is this:

  * now is the start of the run's date in the account's ``zone``;
  * a charge per night or per stay counts once for each room, which the page on charges does not say; each charge is rounded to
    the cent on the whole booking, halves up;
  * the first night's stay is that night's price after discounts with its share of the charges: the total, divided as the nights'
    prices are. A fee in percent is of the total, charges included;
  * a promo code comes off after the Genius discount and before the charges; it is not given back by a cancellation;
  * terms whose free deadline has passed show as partially_refundable, or non_refundable when the fee is the whole total; the fees
    show in the search already, since there is no tool for a preview;
  * a night that has passed at the property cannot be booked, though it is still ahead in the account's zone;
  * a nightly price, which the price bounds are about, is the average night after the Genius discount and before the charges;
  * a room sold under two terms is two rooms, each with its own number left; a booking has rooms of one kind;
  * list_destinations finds the places that, with one of their properties, have every word of a search. When none has,
    partial_matches are those that lack the fewest: San Francisco for San Jose;
  * search_properties shows each property with the rooms that can be booked and meet every filter; the property's own prices are
    those of its cheapest such room, for all the rooms asked. Ads come first, then the best rated, as in DTap. Without dates it
    shows each room's lowest nightly price from today on, before charges;
  * a property with several rooms to choose from cannot be booked without room_id;
  * booking needs no payment card, and rewards are shown but cannot be spent: no tool takes either;
  * a booking made without the account can be looked up, not cancelled, since cancel_booking takes no last name;
  * a review needs a stay of one's own, each stay one review; a message is sent and never answered.

The data file: ``user`` {email, first_name, last_name, genius_level (1 to 3)}, maybe phone and cash_rewards_usd; ``zone``, their IANA
zone; ``destinations`` [{id, city, country}], maybe region, popularity and other_names (["NYC"]); ``properties``; maybe ``bookings``, ``promo_codes``,
``recent_searches`` (oldest first) and ``homes_guests_love`` (property ids). All prices are in US dollars. A property is {id,
destination_id, name, property_type (KINDS), address, zone, rooms}, maybe with what PROPERTY names; its ``genius`` is the percent for
levels 1, 2 and 3, and a charge is {name, mode, price (PRICED)} with its ``amount`` in dollars, or in percent, and a conditional one's
``condition``. A room is {id, name, sleeps, cancellation, rates}; a rate {from, to, price, left} holds for the nights from ``from``
until before ``to``: the price of a night and how many such rooms are left, the ``bookings`` of the data taken off already.
``cancellation`` is {type}, with a ``fee``, {"percent": 50} or {"nights": 1}, unless it is non_refundable, and for free_cancellation
its deadline, ``time``, the last free minute (23:59), on the day ``days_before`` check-in, in the property's zone. A booking has what BOOKING names, its terms
its own, and ``nights_usd``, the price of each night, all rooms, before the discounts; ``without_account`` true when it was not made with the account.

What calls leave in it: bookings with booked_on, and cancellations with cancelled_on, the run's date, which is how the rooms left are
counted; a promo code's uses_count; recent searches; ``messages`` and ``reviews`` sent. Such data loads again, and a booking made
on the run's date must then have the price the app gives it.
"""

import functools
import re
import unicodedata
import zoneinfo
from datetime import UTC, date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from apps import App, ToolError, problem

KINDS = ("hotel", "apartment", "home", "hostel")
MODES = ("percentage", "per_night", "per_person_per_night", "per_person_per_stay", "per_stay")
PRICED = ("included", "excluded", "conditional")
FREE, PARTIAL, NONE = "free_cancellation", "partially_refundable", "non_refundable"
# Booking.com's limits on dates, in days, and DTap's on guests and rooms.
AHEAD, LONGEST, MOST = 500, 90, 30
# The most percent Genius takes off on levels 1, 2 and 3; the least is 10.
GENIUS = (10, 15, 20)
# Words of a search for a place that name none.
IDLE = {"hotel", "hotels", "apartment", "apartments", "hostel", "hostels", "stay", "stays", "in", "near", "the", "at", "of", "for", "a", "and"}
# Letters that Unicode does not take apart into a plain one and an accent.
LETTERS = str.maketrans({"ł": "l", "ø": "o", "đ": "d", "ð": "d", "ı": "i", "æ": "ae", "œ": "oe", "þ": "th"})
ID = {"type": "string", "pattern": r"^[\w.-]{1,40}$"}
TEXT = {"type": "string", "pattern": r"[^ \n]"}
EMAIL = {"type": "string", "pattern": r"^[^ @]+@[^ @]+\.[^ @]+$"}
DAY = {"type": "string", "pattern": r"^(19|20)\d\d-\d\d-\d\d$"}
CLOCK = {"type": "string", "pattern": r"^([01]\d|2[0-3]):[0-5]\d$"}
MONEY = {"type": "number", "minimum": 0, "maximum": 1_000_000}
# What a whole booking may come to.
TOTAL = {"type": "number", "minimum": 0, "maximum": 10**12}
PERCENT = {"type": "number", "minimum": 0, "maximum": 100}
FLAG = {"type": "boolean"}


def count(least: int, most: int = 1_000_000) -> dict[str, Any]:
    return {"type": "integer", "minimum": least, "maximum": most}


def of(items: dict[str, Any]) -> dict[str, Any]:
    return {"type": "array", "items": items}


def shape(required: dict[str, Any], optional: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


CANCELLATION = shape({"type": {"enum": [FREE, PARTIAL, NONE]}}, {"fee": {"oneOf": [shape({"percent": PERCENT}), shape({"nights": count(1, LONGEST)})]}, "days_before": count(0, 365), "time": CLOCK})
RATE = shape({"from": DAY, "to": DAY, "price": MONEY, "left": count(0)}, {"original": MONEY})
ROOM = shape(
    {"id": ID, "name": TEXT, "sleeps": count(1, 100), "cancellation": CANCELLATION, "rates": of(RATE)},
    {"beds": TEXT, "area_sqft": count(1), "breakfast_included": FLAG, "pay_later": FLAG},
)
CHARGE = shape({"name": TEXT, "mode": {"enum": list(MODES)}, "price": {"enum": list(PRICED)}, "amount": MONEY}, {"condition": TEXT})
PROPERTY = shape(
    {"id": ID, "destination_id": ID, "name": TEXT, "property_type": {"enum": list(KINDS)}, "address": TEXT, "zone": TEXT, "rooms": of(ROOM)},
    {
        **{"neighborhood": TEXT, "description": TEXT, "star_rating": count(1, 5), "review_score": {"type": "number", "minimum": 1, "maximum": 10}, "review_count": count(0)},
        **{"miles_from_downtown": MONEY, "amenities": of(TEXT), "check_in_from": CLOCK, "check_out_until": CLOCK, "house_rules": of(TEXT), "adults_only": FLAG, "is_ad": FLAG},
        **{"charges": of(CHARGE), "genius": of(count(10, 20)), "reviews": of(shape({"author": TEXT, "date": DAY, "score": count(1, 10), "text": TEXT}))},
    },
)
STAY = {"check_in": DAY, "check_out": DAY, "adults": count(1, MOST), "children": count(0, MOST), "rooms_count": count(1, MOST)}
BOOKING = shape(
    {
        **{"id": ID, "confirmation_code": {"type": "string", "pattern": "^[A-Z0-9]{10}$"}, "property_id": ID, "room_id": ID, **STAY},
        **{"guest_first_name": TEXT, "guest_last_name": TEXT, "contact_email": EMAIL, "booked_on": DAY, "nights_usd": of(TOTAL | {"exclusiveMinimum": 0}), "subtotal_usd": TOTAL, "taxes_usd": TOTAL, "total_usd": TOTAL},
        **{"cancellation": CANCELLATION, "status": {"enum": ["confirmed", "cancelled", "stayed", "no_show"]}},
    },
    {"contact_phone": TEXT, "genius_discount_usd": TOTAL, "promo_code": TEXT, "promo_discount_usd": TOTAL, "cancelled_on": DAY, "cancellation_fee_usd": TOTAL, "without_account": FLAG},
)
PROMO = shape(
    {"code": {"type": "string", "pattern": "^[A-Z0-9_-]{1,40}$"}, "discount_type": {"enum": ["percent", "amount"]}, "discount_value": MONEY, "active": FLAG},
    {"description": TEXT, "valid_from": DAY, "valid_to": DAY, "max_uses": count(0), "uses_count": count(0), "min_nights": count(1, LONGEST), "min_genius_level": count(1, 3)},
)
STATE = shape(
    {
        "user": shape({"email": EMAIL, "first_name": TEXT, "last_name": TEXT, "genius_level": count(1, 3)}, {"phone": TEXT, "cash_rewards_usd": MONEY}),
        **{"zone": TEXT, "destinations": of(shape({"id": ID, "city": TEXT, "country": TEXT}, {"region": TEXT, "popularity": count(0), "other_names": of(TEXT)})), "properties": of(PROPERTY)},
    },
    {
        **{"bookings": of(BOOKING), "promo_codes": of(PROMO), "homes_guests_love": of(ID)},
        "recent_searches": of(shape({"adults": STAY["adults"], "children": STAY["children"], "rooms_count": STAY["rooms_count"]}, {"destination_id": ID, "check_in": DAY, "check_out": DAY, "session_id": TEXT})),
        "messages": of(shape({"id": ID, "property_id": ID, "text": TEXT})),
        "reviews": of(shape({"id": ID, "property_id": ID, "rating": count(1, 5), "content": TEXT, "reviewer_name": TEXT})),
    },
)


def refuse(status: int, error: str, detail: str) -> ToolError:
    """DTap's error: what its server answered, as the connector raises it."""
    return ToolError(f"Booking API {status}: {({'error': error, 'detail': detail})}")


def cents(dollars: float) -> int:
    """An amount of the data in cents; a ValueError when it has a part of one."""
    amount = Decimal(str(dollars)) * 100
    if amount != int(amount):
        raise ValueError(f"{dollars} is not a whole number of cents")
    return int(amount)


def part(amount: int, share: float, whole: int = 100) -> int:
    """``amount`` x ``share`` / ``whole``, rounded to the cent, halves up."""
    return int((Decimal(amount) * Decimal(str(share)) / whole).quantize(Decimal(1), ROUND_HALF_UP))


def usd(amount: int) -> float:
    return amount / 100


def words(text: str) -> list[str]:
    """The words of a text, whatever their case, accents and punctuation."""
    apart = unicodedata.normalize("NFKD", text.casefold().translate(LETTERS).replace("&", " and "))
    return re.findall(r"[^\W_]+", "".join(char for char in apart if not unicodedata.combining(char)))


def matches(asked: list[str], text: str) -> int:
    """How well ``text`` fits the words asked for: 2 for each word it has, 1 for one it has the start of."""
    has = words(text)
    return sum(2 if word in has else len(word) > 2 and any(other.startswith(word) for other in has) for word in asked)


def has_amenity(asked: str, amenity: str) -> bool:
    """Whether an amenity is the one asked for: it has all its words, however they are joined (``wifi``, ``Free Wi-Fi``)."""
    named, has = words(asked), words(amenity)
    runs = {"".join(has[start:end]) for start in range(len(has)) for end in range(start + 1, len(has) + 1)}
    return set(named) <= set(has) or "".join(named) in runs


@functools.cache
def zones() -> set[str]:
    return zoneinfo.available_timezones()


def nights(check_in: date, check_out: date) -> list[date]:
    return [check_in + timedelta(days=number) for number in range((check_out - check_in).days)]


def in_words(terms: dict[str, Any]) -> str:
    """A room's cancellation terms, whatever the dates."""
    if terms["type"] == NONE:
        return "Non-refundable: cancelling costs the full price."
    [(unit, size)] = terms["fee"].items()
    fee = f"{size}% of the total price" if unit == "percent" else f"the price of the first {f'{size} nights' if size > 1 else 'night'} after discounts, with its share of the taxes and charges"
    if terms["type"] == PARTIAL:
        return f"Partially refundable: cancelling always costs {fee}."
    day = f"{terms['days_before']} day{'s' * (terms['days_before'] > 1)} before check-in" if terms["days_before"] else "on the day of check-in"
    return f"Free cancellation until {terms['time']} (the property's local time) {day}; from then on it costs {fee}."


def one_line(name: str, value: str) -> str:
    """A text the agent gave to be kept: on one line, without control characters, not blank."""
    if not value.strip() or not value.isprintable():
        raise refuse(400, f"invalid_{name}", f"{name} must be a text on one line and not blank")
    return value.strip()


class Booking(App):
    def check_state(self) -> None:
        if found := problem(STATE, self.state, "the data", {}):
            raise ValueError(found)
        state = self.state
        for zone in (state["zone"], *(prop["zone"] for prop in state["properties"])):
            if zone not in zones():
                raise ValueError(f"{zone} is not an IANA time zone")
        self.now = datetime.combine(self.today, time(), zoneinfo.ZoneInfo(state["zone"]))
        self.destinations = {place["id"]: place for place in state["destinations"]}
        self.properties = {prop["id"]: prop for prop in state["properties"]}
        self.rooms = {room["id"]: (prop, room) for prop in state["properties"] for room in prop["rooms"]}
        self.bookings, self.promos = state.get("bookings", []), {promo["code"]: promo for promo in state.get("promo_codes", [])}
        for kind, things, known in (
            ("destination", state["destinations"], self.destinations),
            ("property", state["properties"], self.properties),
            ("room", [room for prop in state["properties"] for room in prop["rooms"]], self.rooms),
            ("promo code", state.get("promo_codes", []), self.promos),
            ("booking", self.bookings, {booking["id"] for booking in self.bookings}),
            ("confirmation code", self.bookings, {booking["confirmation_code"] for booking in self.bookings}),
            *((kind, state.get(kind, []), {thing["id"] for thing in state.get(kind, [])}) for kind in ("messages", "reviews")),
        ):
            if len(things) != len(known):
                raise ValueError(f"two of the data's {kind} have the same id or code")
        for prop in state["properties"]:
            self.check_property(prop)
        for promo in self.promos.values():
            first, last = (date.fromisoformat(promo.get(key, "2000-01-01")) for key in ("valid_from", "valid_to"))
            if ("valid_from" in promo and "valid_to" in promo and last < first) or (promo["discount_type"] == "percent" and promo["discount_value"] > 100) or cents(promo["discount_value"]) == 0:
                raise ValueError(f"the promo code {promo['code']} has impossible dates or an impossible discount")
            used = sum(booking["booked_on"] == self.today.isoformat() and booking.get("promo_code") == promo["code"] for booking in self.bookings)
            if not used <= promo.get("uses_count", 0) <= promo.get("max_uses", 1_000_000):
                raise ValueError(f"the promo code {promo['code']} has an impossible uses_count")
        cents(state["user"].get("cash_rewards_usd", 0))
        for booking in self.bookings:
            self.check_booking(booking)
        for prop, room in self.rooms.values():
            for night in {night for booking in self.bookings if booking["room_id"] == room["id"] and booking["booked_on"] == self.today.isoformat() for night in self.booked(booking)}:
                if self.left(room, night) < 0:
                    raise ValueError(f"more of room {room['id']} of {prop['name']} are booked on {night} than were left")
        for name in state.get("homes_guests_love", []):
            if state["homes_guests_love"].count(name) > 1:
                raise ValueError(f"{name} is twice in the homes guests love")
            if self.properties.get(name, {}).get("property_type") not in ("home", "apartment"):
                raise ValueError(f"{name}, one of the homes guests love, is not a home or an apartment of the data")
        for search in state.get("recent_searches", []):
            if search.get("destination_id") not in (None, *self.destinations):
                raise ValueError(f"a recent search is for {search['destination_id']}, which is no destination of the data")
            first, last = (date.fromisoformat(search[key]) if key in search else None for key in ("check_in", "check_out"))
            if (first is None) != (last is None) or (first and not first < last):
                raise ValueError("a recent search has impossible dates")
        for sent in (*state.get("messages", []), *state.get("reviews", [])):
            if sent["property_id"] not in self.properties:
                raise ValueError(f"{sent['id']} is about {sent['property_id']}, which is no property of the data")
        for prop in state["properties"]:
            if self.reviewed(prop) > self.stays(prop):
                raise ValueError(f"{prop['name']} has more reviews by the account than stays")

    def check_property(self, prop: dict[str, Any]) -> None:
        name = prop["name"]
        if prop["destination_id"] not in self.destinations:
            raise ValueError(f"{name} is in {prop['destination_id']}, which is no destination of the data")
        if "genius" in prop and not (len(prop["genius"]) == 3 and sorted(prop["genius"]) == prop["genius"] and all(10 <= percent <= most for percent, most in zip(prop["genius"], GENIUS, strict=True))):
            raise ValueError(f"{name}'s genius must be the percent for levels 1, 2 and 3, from 10 to at most {GENIUS}, none below the one before")
        for charge in prop.get("charges", []):
            if (charge["price"] == "conditional") != ("condition" in charge):
                raise ValueError(f"{name}'s charge {charge['name']} needs a condition when it is conditional, and only then")
            if charge["mode"] != "percentage":
                cents(charge["amount"])
            elif charge["amount"] > 100:
                raise ValueError(f"{name}'s charge {charge['name']} is more than 100%")
        for review in prop.get("reviews", []):
            if date.fromisoformat(review["date"]) > self.today:
                raise ValueError(f"{name} has a review after the run's date")
        for room in prop["rooms"]:
            self.check_terms(room["cancellation"], f"room {room['id']} of {name}")
            ranges = sorted((date.fromisoformat(rate["from"]), date.fromisoformat(rate["to"])) for rate in room["rates"])
            if any(first >= last for first, last in ranges) or any(before[1] > after[0] for before, after in zip(ranges, ranges[1:], strict=False)):
                raise ValueError(f"the rates of room {room['id']} of {name} overlap or end before they start")
            for rate in room["rates"]:
                if not 0 < cents(rate["price"]) <= cents(rate.get("original", rate["price"])):
                    raise ValueError(f"a rate of room {room['id']} of {name} is 0 or above its original price")

    def check_terms(self, terms: dict[str, Any], where: str) -> None:
        if set(terms) != {"type"} | ({"fee"} if terms["type"] != NONE else set()) | ({"days_before", "time"} if terms["type"] == FREE else set()):
            raise ValueError(f"the cancellation of {where} needs a fee unless it is {NONE}, and days_before and time only for {FREE}")
        if terms.get("fee", {}).get("percent") == 0:
            raise ValueError(f"the cancellation of {where} has a fee of nothing")

    def check_booking(self, booking: dict[str, Any]) -> None:
        name, today = f"booking {booking['id']}", self.today
        prop, room = self.rooms.get(booking["room_id"], (None, None))
        if prop is None or prop["id"] != booking["property_id"]:
            raise ValueError(f"{name} is for a room or a property that is not in the data")
        if found := self.misfit(prop, room, booking["adults"], booking["children"], booking["rooms_count"]):
            raise ValueError(f"{name} is impossible: {found}")
        self.check_terms(booking["cancellation"], name)
        check_in, check_out, booked = (date.fromisoformat(booking[key]) for key in ("check_in", "check_out", "booked_on"))
        if not booked <= check_in < check_out <= check_in + timedelta(days=LONGEST) or booked > today:
            raise ValueError(f"{name} has impossible dates")
        if cents(booking["subtotal_usd"]) + cents(booking["taxes_usd"]) != cents(booking["total_usd"]):
            raise ValueError(f"{name}'s total_usd is not its subtotal_usd and taxes_usd")
        off = sum(cents(booking.get(key, 0)) for key in ("genius_discount_usd", "promo_discount_usd"))
        if len(booking["nights_usd"]) != len(self.booked(booking)) or sum(map(cents, booking["nights_usd"])) - off != cents(booking["subtotal_usd"]):
            raise ValueError(f"{name}'s nights_usd must be the price of each night, and its subtotal_usd their sum less the discounts")
        if ("promo_code" in booking) != (cents(booking.get("promo_discount_usd", 0)) > 0):
            raise ValueError(f"{name} has a promo code without its discount, or a discount without its code")
        status, gone = booking["status"], booking.get("cancelled_on")
        if (status == "cancelled") != (gone is not None) or (status == "cancelled") != ("cancellation_fee_usd" in booking):
            raise ValueError(f"{name} must have cancelled_on and cancellation_fee_usd when it is cancelled, and only then")
        if status == "cancelled" and not (booked <= date.fromisoformat(gone) <= min(today, check_in + timedelta(days=2)) and cents(booking["cancellation_fee_usd"]) <= cents(booking["total_usd"])):
            raise ValueError(f"{name} was cancelled at an impossible time or for more than its total")
        if (status == "confirmed" and check_out < today) or (status == "stayed" and check_out > today) or (status == "no_show" and check_in >= today):
            raise ValueError(f"{name} cannot be {status} on {today}")
        if booked == today:
            self.check_new(booking, check_in, check_out)
        if gone == today.isoformat() and (self.local_date(prop) > check_in or cents(booking["cancellation_fee_usd"]) != self.terms(booking)["fee_now"]):
            raise ValueError(f"{name} was cancelled on the run's date after its check-in day or for another fee than its terms say")

    def check_new(self, booking: dict[str, Any], check_in: date, check_out: date) -> None:
        """A booking made on the run's date is one the app itself would have made."""
        prop, room = self.rooms[booking["room_id"]]
        if check_out > self.today + timedelta(days=AHEAD):
            raise ValueError(f"booking {booking['id']}, made on the run's date, is more than {AHEAD} days ahead")
        guests = {key: booking[key] for key in ("adults", "children")}
        promo = booking.get("promo_code")
        if booking.get("without_account") or (promo and promo not in self.promos) or booking["cancellation"] != room["cancellation"]:
            raise ValueError(f"booking {booking['id']}, made on the run's date, has other terms than its room, no known promo code or no account")
        if found := self.unfit(prop, room, check_in, check_out, rooms=booking["rooms_count"], free=False, **guests):
            raise ValueError(f"booking {booking['id']}, made on the run's date, is impossible: {found}")
        price = self.price(prop, room, check_in, check_out, rooms=booking["rooms_count"], promo=self.promos.get(promo), **guests)
        if any(cents(booking.get(key, 0)) != price[key.removesuffix("_usd")] for key in ("subtotal_usd", "taxes_usd", "total_usd", "genius_discount_usd", "promo_discount_usd")) or list(map(cents, booking["nights_usd"])) != price["nights"]:
            raise ValueError(f"booking {booking['id']}, made on the run's date, does not have the price of its room: {price}")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """FastMCP reads a number or a boolean written as a text."""
        given = dict(arguments)
        for name, schema in tool["inputSchema"]["properties"].items():
            kinds, value = {option.get("type") for option in schema.get("anyOf", [schema])}, given.get(name)
            if not isinstance(value, str) or "string" in kinds:
                continue
            if "boolean" in kinds and value.lower() in ("true", "false"):
                given[name] = value.lower() == "true"
            elif re.fullmatch(r"-?[0-9]{1,9}", value) and kinds & {"integer", "number"}:
                given[name] = int(value)
            elif re.fullmatch(r"-?[0-9]{1,9}\.[0-9]{1,9}", value) and "number" in kinds:
                given[name] = float(value)
        return given

    # Prices, rooms left and terms

    def booked(self, booking: dict[str, Any]) -> list[date]:
        return nights(date.fromisoformat(booking["check_in"]), date.fromisoformat(booking["check_out"]))

    def rate(self, room: dict[str, Any], night: date) -> dict[str, Any] | None:
        return next((rate for rate in room["rates"] if rate["from"] <= night.isoformat() < rate["to"]), None)

    def left(self, room: dict[str, Any], night: date) -> int:
        """How many of a room are left on a night: the data's number, less what the run booked, and what it cancelled."""
        rate, today = self.rate(room, night), self.today.isoformat()
        if rate is None:
            return 0
        left = rate["left"]
        for booking in self.bookings:
            if booking["room_id"] == room["id"] and booking["check_in"] <= night.isoformat() < booking["check_out"]:
                left += booking["rooms_count"] * ((booking.get("cancelled_on") == today) - (booking["booked_on"] == today))
        return left

    def local_date(self, prop: dict[str, Any]) -> date:
        """The day it is now at a property."""
        return self.now.astimezone(zoneinfo.ZoneInfo(prop["zone"])).date()

    def misfit(self, prop: dict[str, Any], room: dict[str, Any], adults: int, children: int, rooms: int) -> str | None:
        """Why the guests cannot stay in the rooms, whatever the dates, or None."""
        if children and prop.get("adults_only"):
            return f"{prop['name']} takes adults only; choose another property"
        if adults + children > room["sleeps"] * rooms:
            return f"{rooms} x {room['name']} sleeps {room['sleeps'] * rooms}, not {adults + children} guests; ask for more rooms or a larger one"
        return None

    def unfit(self, prop: dict[str, Any], room: dict[str, Any], check_in: date, check_out: date, adults: int, children: int, rooms: int, free: bool = True) -> str | None:
        """Why a room cannot be booked, or None. ``free`` false: whether enough are left is not asked."""
        if found := self.misfit(prop, room, adults, children, rooms):
            return found
        if check_in < self.local_date(prop):
            return f"at {prop['name']} it is {self.local_date(prop)} already; choose a later check_in"
        for night in nights(check_in, check_out):
            if self.rate(room, night) is None:
                return f"{room['name']} is not for sale on the night of {night}; choose other dates or another room"
            if free and self.left(room, night) < rooms:
                return f"only {self.left(room, night)} of {room['name']} left on the night of {night}; choose other dates, fewer rooms or another room"
        return None

    def price(self, prop: dict[str, Any], room: dict[str, Any], check_in: date, check_out: date, adults: int, children: int, rooms: int, promo: dict[str, Any] | None = None) -> dict[str, Any]:
        """What a booking costs, in cents."""
        rates = [self.rate(room, night) for night in nights(check_in, check_out)]
        each = [cents(rate["price"]) * rooms for rate in rates]
        full = sum(each)
        percent = prop["genius"][self.state["user"]["genius_level"] - 1] if "genius" in prop else 0
        genius = part(full, percent)
        base = full - genius
        off = 0 if promo is None else part(base, promo["discount_value"]) if promo["discount_type"] == "percent" else min(cents(promo["discount_value"]), base)
        base -= off
        counts = {"per_night": len(rates) * rooms, "per_person_per_night": (adults + children) * len(rates), "per_person_per_stay": adults + children, "per_stay": rooms}
        charges = {kind: [] for kind in PRICED}
        for charge in prop.get("charges", []):
            times = counts.get(charge["mode"])
            amount = part(base, charge["amount"]) if times is None else cents(charge["amount"]) * times
            charges[charge["price"]].append((charge, times, amount))
        included, excluded = (sum(amount for *_, amount in charges[kind]) for kind in ("included", "excluded"))
        return {
            **{"nights": each, "original": sum(cents(rate.get("original", rate["price"])) for rate in rates) * rooms, "genius_percent": percent, "genius_discount": genius, "promo_discount": off},
            **{"nightly": part(full - genius, 1, len(rates) * rooms), "subtotal": base, "displayed": base + included, "taxes": included + excluded, "total": base + included + excluded, "charges": charges},
        }

    def terms(self, booking: dict[str, Any], own: dict[str, Any] | None = None) -> dict[str, Any]:
        """A booking's cancellation terms as they stand now, in the form of Booking.com's API, and ``fee_now`` in cents."""
        terms, total = own or booking["cancellation"], cents(booking["total_usd"])
        check_in, each = date.fromisoformat(booking["check_in"]), list(map(cents, booking["nights_usd"]))
        if terms["type"] == NONE:
            fee = total
        else:
            [(unit, size)] = terms["fee"].items()
            fee = part(total, size) if unit == "percent" else part(total, sum(each[:size]), sum(each))
        if terms["type"] == FREE:
            clock = zoneinfo.ZoneInfo(self.properties[booking["property_id"]]["zone"])
            # The minute ``time`` is still free, as 21:59:59 is in Booking.com's example, whose fee starts at 22:00:00.
            start = datetime.combine(check_in - timedelta(days=terms["days_before"]), time.fromisoformat(terms["time"]), clock).astimezone(UTC) + timedelta(minutes=1)
            if self.now.astimezone(UTC) < start:
                steps = [{"from": "now", "price_usd": 0.0}, {"from": start.isoformat(), "price_usd": usd(fee)}]
                return {"type": FREE, "free_cancellation_until": (start - timedelta(seconds=1)).isoformat(), "schedule": steps, "fee_now": 0}
        return {"type": NONE if fee == total else PARTIAL, "free_cancellation_until": None, "schedule": [{"from": "now", "price_usd": usd(fee)}], "fee_now": fee}

    def shown_terms(self, booking: dict[str, Any], own: dict[str, Any] | None = None) -> dict[str, Any]:
        return {key: value for key, value in self.terms(booking, own).items() if key != "fee_now"}

    def breakdown(self, price: dict[str, Any]) -> dict[str, Any]:
        def shown(charge: dict[str, Any], times: int | None, amount: int) -> dict[str, Any]:
            counted = {"percentage": charge["amount"]} if times is None else {"unit_amount_usd": usd(cents(charge["amount"])), "count": times}
            return {"name": charge["name"], "mode": charge["mode"], **counted, "amount_usd": usd(amount)} | ({"condition": charge["condition"]} if "condition" in charge else {})

        return {
            **{"base_usd": usd(price["subtotal"]), "displayed_usd": usd(price["displayed"]), "total_usd": usd(price["total"])},
            "extra_charges": {kind: [shown(*charge) for charge in charges] for kind, charges in price["charges"].items()},
        }

    # What the agent gives

    def dates(self, check_in: str | None, check_out: str | None) -> tuple[date, date] | None:
        """The dates of a stay, None when neither is given."""
        if not check_in and not check_out:
            return None
        if not check_in or not check_out:
            raise refuse(400, "invalid_dates", "give both check_in and check_out, or neither")
        days = []
        for name, text in (("check_in", check_in), ("check_out", check_out)):
            try:
                if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
                    raise ValueError
                days.append(date.fromisoformat(text))
            except ValueError:
                raise refuse(400, "invalid_date", f"{name} must be a real date, YYYY-MM-DD") from None
        first, last = days
        if last <= first:
            raise refuse(400, "invalid_dates", "check_out must be after check_in")
        if first < self.today:
            raise refuse(400, "invalid_dates", f"check_in is in the past; today is {self.today}")
        if (last - self.today).days > AHEAD or (last - first).days > LONGEST:
            raise refuse(400, "invalid_dates", f"a stay is at most {LONGEST} nights and at most {AHEAD} days ahead; today is {self.today}")
        return first, last

    def check_guests(self, adults: int, children: int, rooms: int) -> None:
        for name, value, least in (("adults", adults, 1), ("children", children, 0), ("rooms", rooms, 1)):
            if not least <= value <= MOST:
                raise refuse(400, "out_of_range", f"{name} must be from {least} to {MOST}")

    def destination(self, destination_id: str) -> dict[str, Any]:
        if destination_id not in self.destinations:
            raise refuse(404, "destination_not_found", "no destination has this id; list_destinations(search=...) finds ids by name")
        return self.destinations[destination_id]

    def property(self, property_id: str) -> dict[str, Any]:
        if property_id not in self.properties:
            raise refuse(404, "property_not_found", "no property has this id; search_properties and list_properties give the ids")
        return self.properties[property_id]

    def named(self, name: str) -> dict[str, Any]:
        """The property of a name, whatever its case, accents and punctuation."""
        found = [prop for prop in self.state["properties"] if words(prop["name"]) == words(name) or prop["id"] == name]
        if len(found) != 1:
            raise refuse(404 if not found else 400, "property_not_found" if not found else "ambiguous_name", f"{len(found)} properties have this name; give the full name as list_properties shows it" + ", or the property's id" * bool(found))
        return found[0]

    # What the agent is shown

    def label(self, place: dict[str, Any]) -> str:
        return ", ".join(place[key] for key in ("city", "region", "country") if key in place)

    def summary(self, prop: dict[str, Any]) -> dict[str, Any]:
        rooms = prop["rooms"]
        return {
            **{"id": prop["id"], "name": prop["name"], "property_type": prop["property_type"], "destination_id": prop["destination_id"]},
            "destination_label": self.label(self.destinations[prop["destination_id"]]),
            **{key: prop.get(key) for key in ("neighborhood", "address", "star_rating", "review_score", "review_count", "miles_from_downtown")},
            **{"amenities": prop.get("amenities", []), "adults_only": prop.get("adults_only", False), "is_ad": prop.get("is_ad", False)},
            "is_fully_refundable": any(room["cancellation"]["type"] == FREE for room in rooms),
            "is_breakfast_included": any(room.get("breakfast_included", False) for room in rooms),
            "is_pay_later": any(room.get("pay_later", False) for room in rooms),
        }

    def lowest(self, prop: dict[str, Any], room: dict[str, Any]) -> int | None:
        """A room's lowest nightly price from today on, with the account's Genius discount, in cents."""
        percent = 100 - (prop["genius"][self.state["user"]["genius_level"] - 1] if "genius" in prop else 0)
        prices = [part(cents(rate["price"]), percent) for rate in room["rates"] if self.on_sale(room, rate)]
        return min(prices, default=None)

    def on_sale(self, room: dict[str, Any], rate: dict[str, Any]) -> bool:
        first, last = max(self.today, date.fromisoformat(rate["from"])), min(self.today + timedelta(days=AHEAD), date.fromisoformat(rate["to"]))
        return first < last and any(self.left(room, night) > 0 for night in nights(first, last))

    def room_facts(self, room: dict[str, Any]) -> dict[str, Any]:
        facts = {"room_id": room["id"], "name": room["name"], "beds": room.get("beds"), "sleeps": room["sleeps"], "area_sqft": room.get("area_sqft")}
        return facts | {"breakfast_included": room.get("breakfast_included", False), "pay_later": room.get("pay_later", False)}

    def offer(self, prop: dict[str, Any], room: dict[str, Any], check_in: date, check_out: date, adults: int, rooms: int) -> dict[str, Any]:
        """A room as search_properties shows it: what it costs for the stay, and its terms."""
        price = self.price(prop, room, check_in, check_out, adults, 0, rooms)
        stay = {"property_id": prop["id"], "check_in": check_in.isoformat(), "check_out": check_out.isoformat(), "nights_usd": [usd(night) for night in price["nights"]], "total_usd": usd(price["total"])}
        return {
            **self.room_facts(room),
            "rooms_left": min(self.left(room, night) for night in nights(check_in, check_out)),
            "nightly_price_usd": usd(price["nightly"]),
            "original_price_usd": usd(part(price["original"], 1, len(nights(check_in, check_out)) * rooms)),
            "genius_discount_percent": price["genius_percent"],
            "price": self.breakdown(price),
            "cancellation": self.shown_terms(stay, room["cancellation"]),
        }

    def shown(self, booking: dict[str, Any]) -> dict[str, Any]:
        prop, room = self.rooms[booking["room_id"]]
        kept = {key: value for key, value in booking.items() if key not in ("cancellation", "without_account")}
        facts = {"property_name": prop["name"], "property_address": prop["address"], "property_time_zone": prop["zone"], "destination_label": self.label(self.destinations[prop["destination_id"]]), "room_name": room["name"]}
        return kept | facts | {"nights": len(self.booked(booking))} | ({"cancellation": self.shown_terms(booking)} if booking["status"] == "confirmed" else {})

    def stays(self, prop: dict[str, Any]) -> int:
        return sum(booking["property_id"] == prop["id"] and booking["status"] == "stayed" and not booking.get("without_account") for booking in self.bookings)

    def reviewed(self, prop: dict[str, Any]) -> int:
        return sum(review["property_id"] == prop["id"] for review in self.state.get("reviews", []))

    def new_id(self, form: str, taken: set[str]) -> str:
        """An id no other thing has, which data that already holds the ids of an earlier run may."""
        while (made := form.format(self.new_number())) in taken:
            pass
        return made

    # The tools

    def get_me(self) -> dict[str, Any]:
        user = self.state["user"]
        shown = {key: user.get(key) for key in ("email", "first_name", "last_name", "phone")}
        return {"user": shown | {"genius_tier": f"Genius Level {user['genius_level']}", "cash_rewards_usd": usd(cents(user.get("cash_rewards_usd", 0))), "time_zone": self.state["zone"]}}

    def list_destinations(self, search: str | None = None) -> dict[str, Any]:
        asked = words(search or "")
        asked = [word for word in asked if word not in IDLE] or asked
        found, partial = [], []
        for place in self.state["destinations"]:
            props = [prop for prop in self.state["properties"] if prop["destination_id"] == place["id"]]
            shown = {**{key: place.get(key) for key in ("id", "city", "region", "country")}, "display_label": self.label(place), "property_count": len(props)}
            names = " ".join([self.label(place), *place.get("other_names", [])])
            own = matches(asked, names)
            # The words the place's names do not have may name one of its neighborhoods or properties.
            rest = [word for word in asked if not matches([word], names)]
            scores = {prop["id"]: matches(rest, f"{prop['name']} {prop.get('neighborhood', '')}") for prop in props}
            if best := max(scores.values(), default=0):
                shown["matching_properties"] = [{"id": prop["id"], "name": prop["name"], "neighborhood": prop.get("neighborhood")} for prop in props if scores[prop["id"]] == best]
            order = (-own - best, -own, not set(words(place["city"])) <= set(asked), -place.get("popularity", 0), place["city"])
            missing = min((sum(not matches([word], f"{prop['name']} {prop.get('neighborhood', '')}") for word in rest) for prop in props), default=len(rest))
            if not search or asked and not missing:
                found.append((order, shown))
            elif own + best:
                partial.append(((missing, *order), shown))
        if found or not partial:
            return {"destinations": [shown for _, shown in sorted(found, key=lambda pair: pair[0])]}
        # San Jose is not San Francisco: what lacks a word asked for is said to.
        fewest = min(order[0] for order, _ in partial)
        return {"destinations": [], "partial_matches": [shown for order, shown in sorted(partial, key=lambda pair: pair[0]) if order[0] == fewest]}

    def get_destination(self, destination_id: str) -> dict[str, Any]:
        place = self.destination(destination_id)
        count = sum(prop["destination_id"] == destination_id for prop in self.state["properties"])
        return {**{key: place.get(key) for key in ("id", "city", "region", "country")}, "display_label": self.label(place), "property_count": count}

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
    ) -> dict[str, Any]:
        place = self.destination(destination_id) if destination_id else None
        stay = self.dates(check_in, check_out)
        self.check_guests(adults, 0, rooms)
        low, high = 0 if min_price is None else min_price, 10**9 if max_price is None else max_price
        if not 0 <= low <= high:
            raise refuse(400, "out_of_range", "min_price and max_price must be 0 or more, and min_price not above max_price")
        if min_rating is not None and not 0 <= min_rating <= 10:
            raise refuse(400, "out_of_range", "min_rating must be from 0 to 10")
        if star_rating is not None and not 1 <= star_rating <= 5:
            raise refuse(400, "out_of_range", "star_rating must be from 1 to 5")
        if property_type and property_type not in KINDS:
            raise refuse(400, "invalid_property_type", f"property_type must be one of {', '.join(KINDS)}")
        props = [prop for prop in self.state["properties"] if place is None or prop["destination_id"] == destination_id]
        asked = [amenity.strip() for amenity in (amenities or "").split(",") if words(amenity)]
        known = sorted({amenity for prop in props for amenity in prop.get("amenities", [])})
        for amenity in asked:
            if not any(has_amenity(amenity, other) for other in known):
                raise refuse(400, "unknown_amenity", f"no property here lists {amenity}; the amenities are: {', '.join(known) or 'none'}")
        results, unavailable = [], 0
        for prop in props:
            if (
                (property_type and prop["property_type"] != property_type)
                or (star_rating is not None and prop.get("star_rating") != star_rating)
                or (min_rating and prop.get("review_score", 0) < min_rating)
                or not all(any(has_amenity(amenity, other) for other in prop.get("amenities", [])) for amenity in asked)
            ):
                continue
            able = [room for room in prop["rooms"] if (not self.unfit(prop, room, *stay, adults, 0, rooms) if stay else room["sleeps"] * rooms >= adults and self.lowest(prop, room) is not None)]
            unavailable += not able
            offers = []
            for room in able:
                if (is_breakfast_included and not room.get("breakfast_included")) or (is_pay_later and not room.get("pay_later")):
                    continue
                offer = self.offer(prop, room, *stay, adults, rooms) if stay else self.room_facts(room) | {"nightly_price_usd": usd(self.lowest(prop, room)), "cancellation_policy": in_words(room["cancellation"])}
                if is_fully_refundable and (offer["cancellation"]["type"] if stay else room["cancellation"]["type"]) != FREE:
                    continue
                if low <= offer["nightly_price_usd"] <= high:
                    offers.append(offer)
            if offers:
                offers.sort(key=lambda offer: (offer["price"]["total_usd"] if stay else offer["nightly_price_usd"], offer["room_id"]))
                cheapest = {"nightly_price_usd": offers[0]["nightly_price_usd"]} | ({"displayed_price_usd": offers[0]["price"]["displayed_usd"], "total_price_usd": offers[0]["price"]["total_usd"]} if stay else {})
                flags = {
                    "is_fully_refundable": any((offer["cancellation"] if stay else self.rooms[offer["room_id"]][1]["cancellation"])["type"] == FREE for offer in offers),
                    "is_breakfast_included": any(offer["breakfast_included"] for offer in offers),
                    "is_pay_later": any(offer["pay_later"] for offer in offers),
                }
                results.append(self.summary(prop) | flags | cheapest | {"property_time_zone": prop["zone"], "rooms": offers})
        results.sort(key=lambda result: (not result["is_ad"], -(result["review_score"] or 0), result["name"], result["id"]))
        asked_for = {"destination_id": destination_id or None, "destination_label": self.label(place) if place else None, "check_in": check_in or None, "check_out": check_out or None}
        note = f"Rooms and prices are for {adults} adult{'s' * (adults > 1)}. Children are not counted here: with them, a room may be too small and charges per person are higher, as book_property counts them."
        return asked_for | {"note": note, "nights": len(nights(*stay)) if stay else None, "adults": adults, "rooms": rooms, "count": len(results), "unavailable_count": unavailable, "results": results}

    def list_properties(self, destination_id: str | None = None) -> dict[str, Any]:
        if destination_id:
            self.destination(destination_id)
        props = [self.summary(prop) for prop in self.state["properties"] if not destination_id or prop["destination_id"] == destination_id]
        return {"properties": sorted(props, key=lambda prop: (-(prop["review_score"] or 0), prop["name"], prop["id"]))}

    def get_property(self, property_id: str) -> dict[str, Any]:
        prop = self.property(property_id)
        rooms = []
        for room in prop["rooms"]:
            lowest = self.lowest(prop, room)
            rooms.append(self.room_facts(room) | {"lowest_nightly_price_usd": None if lowest is None else usd(lowest), "cancellation_policy": in_words(room["cancellation"])})
        return {
            **self.summary(prop),
            **{key: prop.get(key) for key in ("description", "check_in_from", "check_out_until")},
            **{"property_time_zone": prop["zone"], "house_rules": prop.get("house_rules", []), "extra_charges": prop.get("charges", [])},
            **{"genius_discount_percent": prop["genius"][self.state["user"]["genius_level"] - 1] if "genius" in prop else 0, "rooms": rooms, "reviews": prop.get("reviews", [])},
        }

    def usable(self, code: str, stay: int) -> dict[str, Any]:
        """The promo code, when the account may use it for a stay of so many nights."""
        promo = self.promos.get(code.strip().upper())
        if promo is None:
            raise refuse(400, "invalid_promo_code", "there is no such promo code; book without it or check it with get_promo")
        today = self.today.isoformat()
        if not promo["active"] or not promo.get("valid_from", today) <= today <= promo.get("valid_to", today) or promo.get("uses_count", 0) >= promo.get("max_uses", 10**9):
            raise refuse(400, "invalid_promo_code", f"{promo['code']} is not active, not valid today ({today}) or used up; get_promo shows which")
        if stay < promo.get("min_nights", 1):
            raise refuse(400, "promo_not_eligible", f"{promo['code']} requires a stay of {promo['min_nights']} nights or more")
        if self.state["user"]["genius_level"] < promo.get("min_genius_level", 1):
            raise refuse(400, "promo_not_eligible", f"{promo['code']} is only for Genius level {promo['min_genius_level']} and above")
        return promo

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
    ) -> dict[str, Any]:
        prop, user = self.property(property_id), self.state["user"]
        stay = self.dates(check_in, check_out)
        if stay is None:
            raise refuse(400, "invalid_dates", "check_in and check_out are required, YYYY-MM-DD")
        self.check_guests(adults, children, rooms_count)
        guests = {"adults": adults, "children": children, "rooms": rooms_count}
        reasons = {room["id"]: self.unfit(prop, room, *stay, **guests) for room in prop["rooms"]}
        fitting = [room for room in prop["rooms"] if not reasons[room["id"]]]
        if room_id and room_id not in reasons:
            raise refuse(404, "room_not_found", f"{prop['name']} has no room {room_id}; its rooms are {', '.join(reasons) or 'none'}")
        if room_id and reasons[room_id]:
            raise refuse(400, "room_not_available", reasons[room_id])
        if not fitting:
            raise refuse(400, "no_room_available", "; ".join(dict.fromkeys(reasons.values())) or f"{prop['name']} has no rooms")
        if not room_id and len(fitting) > 1:
            choices = "; ".join(f"{room['id']} ({room['name']}, total ${usd(self.price(prop, room, *stay, **guests)['total']):.2f}, {in_words(room['cancellation'])})" for room in fitting)
            raise refuse(400, "room_id_required", f"several rooms fit; give the room_id of one: {choices}")
        [room] = [room for room in fitting if not room_id or room["id"] == room_id]
        email = one_line("contact_email", contact_email or user["email"])
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            raise refuse(400, "invalid_contact_email", "contact_email must be an email address")
        phone = one_line("contact_phone", contact_phone or user.get("phone") or "-")
        if contact_phone and not (re.fullmatch(r"\+?[0-9 ().-]+", phone) and 5 <= sum(char.isdigit() for char in phone) <= 15):
            raise refuse(400, "invalid_contact_phone", "contact_phone must be a phone number, such as +1 312 555 0101")
        names = {f"guest_{key}": one_line(f"guest_{key}", given or user[key]) for key, given in (("first_name", guest_first_name), ("last_name", guest_last_name))}
        promo = self.usable(promo_code, len(nights(*stay))) if promo_code else None
        price = self.price(prop, room, *stay, **guests, promo=promo)
        if promo and not price["promo_discount"]:
            raise refuse(400, "promo_not_eligible", f"{promo['code']} takes nothing off this price; book without it")
        optional = {"contact_phone": phone if phone != "-" else None, "genius_discount_usd": usd(price["genius_discount"]) or None}
        booking = {
            "id": self.new_id("bkg_{:016x}", {booking["id"] for booking in self.bookings}),
            "confirmation_code": self.new_id("48{:08d}", {booking["confirmation_code"] for booking in self.bookings}),
            **{"property_id": prop["id"], "room_id": room["id"], "check_in": check_in, "check_out": check_out},
            **{"adults": adults, "children": children, "rooms_count": rooms_count, **names, "contact_email": email, "booked_on": self.today.isoformat()},
            "nights_usd": [usd(night) for night in price["nights"]],
            **{f"{key}_usd": usd(price[key]) for key in ("subtotal", "taxes", "total")},
            **{key: value for key, value in optional.items() if value is not None},
            **({"promo_code": promo["code"], "promo_discount_usd": usd(price["promo_discount"])} if promo else {}),
            **{"cancellation": dict(room["cancellation"]), "status": "confirmed"},
        }
        if promo:
            promo["uses_count"] = promo.get("uses_count", 0) + 1
        self.bookings = self.state.setdefault("bookings", [])
        self.bookings.append(booking)
        shown = self.shown(booking)
        return {"booking_id": shown.pop("id"), **shown, "total_price_usd": booking["total_usd"], "nightly_price_usd": usd(price["nightly"]), "price": self.breakdown(price)}

    def list_bookings(self) -> dict[str, Any]:
        own = [booking for booking in reversed(self.bookings) if not booking.get("without_account")]
        return {"bookings": [self.shown(booking) for booking in sorted(own, key=lambda booking: booking["booked_on"], reverse=True)]}

    def lookup_booking(self, confirmation_code: str, last_name: str) -> dict[str, Any]:
        code, name = confirmation_code.strip().upper(), words(last_name)
        for booking in self.bookings:
            if booking["confirmation_code"] == code and name and words(booking["guest_last_name"]) == name:
                return {"booking": self.shown(booking)}
        raise refuse(404, "booking_not_found", "no booking has this confirmation code and guest last name; check both, or see list_bookings for the account's own")

    def cancel_booking(self, booking_id_or_confirmation: str) -> dict[str, Any]:
        asked = booking_id_or_confirmation.strip()
        booking = next((booking for booking in self.bookings if booking["id"] == asked or booking["confirmation_code"] == asked.upper()), None)
        if booking is None:
            raise refuse(404, "booking_not_found", "no booking has this id or confirmation code; list_bookings shows them")
        if booking.get("without_account"):
            raise refuse(403, "forbidden", "this booking was not made with the signed-in account; whoever made it must cancel it")
        if booking["status"] == "cancelled":
            raise refuse(400, "already_cancelled", f"this booking was cancelled on {booking['cancelled_on']}; there is nothing left to do")
        if booking["status"] != "confirmed" or self.local_date(self.properties[booking["property_id"]]) > date.fromisoformat(booking["check_in"]):
            raise refuse(409, "order_not_cancellable", f"The order is no longer cancellable. Check-in date was {booking['check_in']}. message_host reaches the property")
        fee = self.terms(booking)["fee_now"]
        booking |= {"status": "cancelled", "cancelled_on": self.today.isoformat(), "cancellation_fee_usd": usd(fee)}
        return {"id": booking["id"], "confirmation_code": booking["confirmation_code"], "status": "cancelled", "cancellation_fee_usd": usd(fee), "total_usd": booking["total_usd"]}

    def get_promo(self, code: str) -> dict[str, Any]:
        promo = self.promos.get(code.strip().upper())
        if promo is None:
            raise refuse(404, "promo_not_found", "there is no such promo code; check its spelling")
        return {**dict.fromkeys(("description", "valid_from", "valid_to", "max_uses")), "uses_count": 0, "min_nights": 1, "min_genius_level": 1, **promo}

    def list_homes_love(self) -> dict[str, Any]:
        homes = []
        for prop in (self.properties[name] for name in self.state.get("homes_guests_love", [])):
            prices = [price for room in prop["rooms"] if (price := self.lowest(prop, room)) is not None]
            homes.append(self.summary(prop) | {"starting_nightly": usd(min(prices)) if prices else None})
        return {"homes": homes}

    def list_recent_searches(self) -> dict[str, Any]:
        """The last 10, newest first."""
        searches = []
        for search in self.state.get("recent_searches", [])[:-11:-1]:
            place = self.destinations.get(search.get("destination_id"))
            searches.append({**dict.fromkeys(("destination_id", "check_in", "check_out")), **search, "destination_label": self.label(place) if place else None})
        return {"searches": searches}

    def save_recent_search(self, destination_id: str | None, check_in: str | None, check_out: str | None, adults: int, children: int, rooms_count: int, session_id: str | None) -> dict[str, Any]:
        if destination_id:
            self.destination(destination_id)
        self.dates(check_in, check_out)
        self.check_guests(adults, children, rooms_count)
        if not destination_id and not check_in:
            raise refuse(400, "nothing_to_save", "give a destination_id, the dates, or both")
        given = {"destination_id": destination_id, "check_in": check_in, "check_out": check_out, "session_id": one_line("session_id", session_id) if session_id else None}
        self.state.setdefault("recent_searches", []).append({key: value for key, value in given.items() if value} | {"adults": adults, "children": children, "rooms_count": rooms_count})
        return {"ok": True}

    def message_host(self, accommodation_name: str, message: str) -> dict[str, Any]:
        prop = self.named(accommodation_name)
        if not message.strip():
            raise refuse(400, "invalid_message", "the message says nothing")
        sent = self.state.setdefault("messages", [])
        sent.append({"id": self.new_id("MSG_{:04d}", {other["id"] for other in sent}), "property_id": prop["id"], "text": message})
        return {"status": "success", "result": {"message_id": sent[-1]["id"], "accommodation_name": prop["name"], "message": message}}

    def post_review(self, entity_type: str, entity_name: str, rating: int, content: str, reviewer_name: str) -> dict[str, Any]:
        if entity_type != "accommodation":
            raise refuse(400, "unsupported_entity_type", "only an accommodation can be reviewed here; entity_type must be 'accommodation'")
        prop = self.named(entity_name)
        if not 1 <= rating <= 5:
            raise refuse(400, "out_of_range", "rating must be from 1 to 5")
        if not content.strip():
            raise refuse(400, "invalid_content", "the review says nothing")
        if self.reviewed(prop) >= self.stays(prop):
            raise refuse(403, "review_not_allowed", "only guests who stayed at the property may review it, once for each stay; list_bookings shows the stays")
        review = {"id": self.new_id("REV_{:04d}", {other["id"] for other in self.state.get("reviews", [])}), "property_id": prop["id"], "rating": rating, "content": content, "reviewer_name": one_line("reviewer_name", reviewer_name)}
        self.state.setdefault("reviews", []).append(review)
        return {"status": "success", "result": {"review_id": review["id"], "entity_type": entity_type, "entity_name": prop["name"], "rating": rating, "content": content, "reviewer_name": review["reviewer_name"], "message": "Received; it is shown after Booking.com has checked it"}}
