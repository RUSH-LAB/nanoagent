"""Uber rides, through the most complete open connector to a rider's account.

The tools and their schemas (connector.json) are those of https://github.com/benjamin-di/uber-mcp-server 0.12.1 at commit 62cb343
(MIT, see LICENSE), read from src/uber_mcp/server.py: 11 of its 13. Left out are uber_connect, a link to sign in, and
uber_status, the server's own upkeep; the sentence of its instructions that names uber_connect is left out too. Answers and
errors have the connector's form, the errors a ``next_step`` of ours where its own speaks of another moment or of its operator.
Uber's own server shows its tools only to who signs in. This one is read and book: it cannot save a place, rate, tip or pay.

As the connector has it, beside what its tools' descriptions say: a token used again answers as the first time; no two reservations
within an hour of each other; what was booked counts towards the 24 hours' cap though cancelled; stops, at most 4, are for a ride now
only; the hour that daylight saving repeats cannot be reserved.

What Uber itself says, read on 2026-12-25:

  * help.uber.com/en/riders/article/what-is-uber-reserve: reservations at "maximum 90 days and minimum 30 minutes in advance";
  * help.uber.com/en/riders/article/using-uber-reserve: "You can cancel a reservation at no charge up to an hour before the start
    of the ride"; later, when "the reservation has already been accepted by a driver", there is a fee, told by the terms; "All
    reservations will have an upfront price"; airport pickups can be reserved, which the connector itself leaves to Uber's app.

Where neither settles it, the choice made here is this:

  * now is the start of the run's date in the account's ``zone``, and time stands still: a ride just requested is looking for a
    driver and stays so, waiting for it changes nothing, a quote holds for 10 minutes and a preview does not run out;
  * cancelling a ride that has no driver yet is free; for one that has, the data gives the fee; one under way cannot be cancelled;
  * a text must have every word it says in the place's name, address, other names or kind, and one of them outside the city, the
    state and the postcode; the places of that name come first, then the nearest: to the rider for a pickup, to the pickup for the
    rest. A city, a state or a postcode alone is no place;
    an address in the United States may be said with the country or without. A search lists a place when any word fits, the best first, 10 at most;
  * a point is the place or the terminal within 100 m of it; there are prices only between places the data has a route for, the
    same both ways unless it says ``one_way``, and the same at each terminal;
  * a cancelled ride or reservation is in the history, with the fee as its fare and "Canceled" beside it; a time in another year than
    the run's says the year;
  * a confirmation is refused when money is owed from an earlier trip (ARREARS), and when the ride is to be paid with Uber Cash, the
    type stored_value, and that holds less than the fare (INSUFFICIENT_FUNDS); a booking does not lower the balance.

The data file, in US dollars and miles, has what STATE names. ``zone`` is an IANA zone; ``here`` is where Uber thinks the rider is;
``caps`` are the connector's; the first of ``payment_methods`` is the app's choice; ``completed_trips`` is for when there were more than ``trips``
holds. A place is {id (ChIJ...), name, address, latitude, longitude}, a plain address with the street as its name and the city as its
address. A route is {from, to, miles, minutes, options}, and an option of it has a price with pickup_minutes (a ride now), a
reserve_price, or both. Ends are place ids, or "<id>#<terminal>". Times are ISO with their offset.

What calls leave in it: ``current_ride``, ``reservations`` and their status, ``trips`` for a ride cancelled, and ``caps.spent_24h``.
"""

import functools
import hashlib
import json
import math
import re
import uuid
import zoneinfo
from datetime import UTC, datetime, time, timedelta
from decimal import Decimal
from typing import Any

import apps
from apps import App, ToolError, problem

HELD, TOKEN_LASTS, MOST_STOPS, MOST_FOUND = 600, 600, 4, 10  # seconds, seconds, places, places
SOONEST, LATEST, FREE_UNTIL, APART = 30 * 60, 90 * 86400, 60 * 60, 60 * 60  # seconds
NEAR, FASTEST = 100, 100  # metres, miles an hour
# Uber's word for each state of a ride, and the connector's for the pickup.
STATES = {
    "finding_driver": ("Dispatching", "finding_driver"), "on_the_way": ("WaitingForPickup", "on_the_way"), "arriving": ("ArrivingAtPickup", "arriving"),
    "arrived": ("WaitingForPickup", "arrived"), "on_trip": ("OnTrip", "picked_up"),
}
NEXT = {
    "invalid_argument": "Fix the arguments and call again.",
    "place_not_found": "Make it more specific (add the street or city), or pass a saved place's label, a place id from uber_places, or 'lat,lng'.",
    "terminal_needed": "This airport has several terminals. Nothing was booked. Ask the person which terminal (uber_places lists each one's airlines), then pass that terminal's 'lat,lng'.",
    "no_rides": "Uber offers no rides for this trip.",
    "option_not_found": "Call uber_ride_options and use one of its options' ids or names.",
    "payment_not_found": "No payment method on the account matches. uber_account lists them; pass one's id or name.",
    "over_cap": "The fare exceeds this server's cap (per ride or rolling 24-hour total). Nothing was booked. Tell the person; they can book in the Uber app.",
    "confirm_invalid": "That confirm token is unknown or for another ride. Call again without confirm for a fresh preview and ask the person.",
    "trip_active": "A ride is already active on this account. Check uber_ride_status; it must end or be cancelled before another one is requested.",
    "no_active_trip": "There is no active ride on this account. uber_trips lists reservations and past rides.",
    "uber_refused": "Uber did not accept the request; nothing was booked.",
    "reservation_unavailable": "uber_ride_options with pickup_at and timezone lists what can be reserved.",
    "pickup_time_unavailable": "The pickup is outside Uber's current booking window. Choose another time and preview again.",
    "reservation_not_found": "There is no active reservation with this id on the account. uber_trips lists the upcoming ones.",
    "reservation_conflict": "A reservation already exists within an hour of this pickup time. Review upcoming trips before booking another.",
    "cancellation_terms_unavailable": "The ride is under way. Nothing was cancelled. The person can end it in the Uber app.",
}
SHORT = {
    "street": "st", "avenue": "ave", "av": "ave", "boulevard": "blvd", "road": "rd", "drive": "dr", "lane": "ln", "place": "pl", "square": "sq", "court": "ct",
    "highway": "hwy", "parkway": "pkwy", "saint": "st", "mount": "mt", "north": "n", "south": "s", "east": "e", "west": "w", "suite": "ste",
}
US_STATES = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split())

TEXT = {"type": "string", "pattern": r"\S"}
MONEY = {"type": "number", "minimum": 0, "maximum": 10_000}
PRICE = MONEY | {"exclusiveMinimum": 0}
RATING = {"type": "number", "minimum": 1, "maximum": 5}
UUID = {"type": "string", "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"}
WHEN = {"type": "string", "pattern": r"^20\d\d-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$"}
FLAG = {"type": "boolean"}


def shape(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "object", "properties": needed | (maybe or {}), "required": list(needed), "additionalProperties": False}


def some(item: dict, **limits) -> dict:
    return {"type": "array", "items": item, **limits}


def count(least: int, most: int = 100_000) -> dict:
    return {"type": "integer", "minimum": least, "maximum": most}


POINT = {"latitude": {"type": "number", "minimum": -90, "maximum": 90}, "longitude": {"type": "number", "minimum": -180, "maximum": 180}}
STOPS = some(TEXT, minItems=1, maxItems=MOST_STOPS)
ENDS = {"pickup": TEXT, "dropoff": TEXT}
DRIVER = shape({"name": TEXT}, {"rating": RATING})
PLACE = shape(
    {"id": {"type": "string", "pattern": "^ChIJ[A-Za-z0-9_-]{4,250}$"}, "name": TEXT, "address": TEXT, **POINT},
    {"kind": TEXT, "zone": TEXT, "aliases": some(TEXT), "terminals": some(shape({"name": TEXT, **POINT, "airlines": some(TEXT)}), minItems=1)},
)
ROUTE = shape(
    {"from": TEXT, "to": TEXT, "miles": PRICE, "minutes": count(1), "options": some(shape({"option": TEXT}, {"price": PRICE, "pickup_minutes": count(0, 600), "reserve_price": PRICE}), minItems=1)},
    {"stops": STOPS, "one_way": FLAG},
)
TRIP = shape(
    {"id": UUID, "status": {"enum": ["COMPLETED", "CANCELED"]}, "option": TEXT, **ENDS, "begin_at": WHEN, "fare": MONEY, "payment": TEXT},
    {
        **{"stops": STOPS, "end_at": WHEN, "miles": PRICE, "driver": TEXT, "vehicle": shape({"description": TEXT}, {"year": count(1980, 2100)}), "rating_given": count(1, 5), "scheduled": FLAG},
        "items": some(shape({"label": TEXT, "amount": {"type": "number", "minimum": -10_000, "maximum": 10_000}}), minItems=1),
    },
)
RESERVATION = shape(
    {"id": UUID, "trip_id": UUID, "status": {"enum": ["ACTIVE", "CANCELED"]}, "option": TEXT, **ENDS, "pickup_at": WHEN, "price": PRICE, "payment": TEXT},
    {"driver": DRIVER, "cancel_fee": MONEY},
)
CURRENT = shape(
    {"id": UUID, "state": {"enum": list(STATES)}, "option": TEXT, **ENDS, "price": PRICE, "payment": TEXT},
    {
        **{"stops": STOPS, "driver": DRIVER, "pin": {"type": "string", "pattern": r"^\d{4}$"}, "eta_minutes": count(0, 600), "minutes_left": count(0, 6000), "cancel_fee": MONEY},
        "vehicle": shape({"color": TEXT, "make": TEXT, "model": TEXT, "plate": TEXT}),
    },
)
STATE = shape(
    {
        "user": shape({"first_name": TEXT}, {"rating": RATING, "country": TEXT, "uber_one": FLAG, "uber_cash": MONEY, "completed_trips": count(0), "owes": shape({"amount": PRICE, "trip": UUID})}),
        **{"zone": TEXT, "here": shape({"city": TEXT, **POINT}), "caps": shape({"per_ride": PRICE, "per_24h": MONEY}, {"spent_24h": MONEY})},
        "payment_methods": some(shape({"id": UUID, "name": TEXT, "type": TEXT}), minItems=1),
        "options": some(shape({"name": TEXT, "tier": TEXT, "seats": count(1, 20)}, {"description": TEXT, "reserve_cancel_fee": MONEY}), minItems=1),
        "places": some(PLACE),
    },
    {"saved": some(shape({"label": TEXT, "place": TEXT})), "routes": some(ROUTE), "trips": some(TRIP), "reservations": some(RESERVATION), "current_ride": CURRENT},
)


def refuse(code: str, detail: str = "", **extra: Any) -> ToolError:
    """The connector's error; ``detail`` says what is wrong before what to do."""
    step = f"{detail}. {NEXT[code]}" if detail else NEXT[code]
    return ToolError(json.dumps({"error": {"code": code, "next_step": step, "retryable": False, **extra}}, ensure_ascii=False, separators=(",", ":")))


def cents(dollars: float) -> int:
    """An amount of the data in cents; a ValueError when it has a part of one."""
    amount = Decimal(str(dollars)) * 100
    if amount != int(amount):
        raise ValueError(f"{dollars} is not a whole number of cents")
    return int(amount)


def usd(amount: int) -> str:
    return f"{'-' * (amount < 0)}${abs(amount) / 100:,.2f}"


def money(amount: int) -> dict:
    return {"cents": amount, "currency": "USD", "display": f"USD {amount / 100:,.2f}"}


def priced(dollars: float) -> dict:
    return {"display": usd(cents(dollars)), "cents": cents(dollars), "currency": "USD", "kind": "fixed"}


def filled(answer: dict) -> dict:
    return {key: value for key, value in answer.items() if value is not None and value != []}


def apart(one: dict, other: dict) -> float:
    """The metres between two points in a straight line."""
    lat, to_lat = math.radians(one["latitude"]), math.radians(other["latitude"])
    half = math.sin((to_lat - lat) / 2) ** 2 + math.cos(lat) * math.cos(to_lat) * math.sin(math.radians(other["longitude"] - one["longitude"]) / 2) ** 2
    return 2 * 6_371_000 * math.asin(min(1, math.sqrt(half)))


def plain(text: str) -> str:
    """The text with the words of addresses in their short forms: Main Street is Main St."""
    return re.sub(r"[^\W\d_]+", lambda word: SHORT.get(word[0].casefold(), word[0]), text)


def terms(text: str) -> list[str]:
    """The words ``text`` is looked for by, without the small ones."""
    found = apps.terms(plain(re.sub(r"\bU\.\s?S\.(?:\s?A\.)?", "USA", text)))
    return [term for term in found if term.casefold() not in apps.SMALL] or found


def point(text: str) -> dict | None:
    """The point of lat,lng, or None for any other text."""
    found = re.fullmatch(r"\s*(-?[0-9]{1,2}(?:\.[0-9]{1,20})?)\s*,\s*(-?[0-9]{1,3}(?:\.[0-9]{1,20})?)\s*", text)
    if found and not (abs(float(found[1])) <= 90 and abs(float(found[2])) <= 180):
        raise refuse("invalid_argument", "coordinates out of range")
    return {"latitude": float(found[1]), "longitude": float(found[2])} if found else None


@functools.cache
def zones() -> set[str]:
    return zoneinfo.available_timezones()


def zone_of(name: str | None) -> zoneinfo.ZoneInfo:
    if (name or "UTC") not in zones():
        raise refuse("invalid_argument", "timezone must be an IANA time zone, such as Europe/London")
    return zoneinfo.ZoneInfo(name or "UTC")


def utc(moment: datetime) -> str:
    return moment.astimezone(UTC).isoformat(timespec="seconds")


def lasted(minutes: int) -> str:
    return f"{minutes // 60} hr {minutes % 60} min" if minutes >= 60 else f"{minutes} min"


class Uber(App):
    def __init__(self, state: dict, today: Any) -> None:
        super().__init__(state, today)
        # The previews not yet confirmed and the answers to those that were, by their tokens. No part of the account.
        self.previews: dict[str, dict] = {}
        self.answers: dict[str, tuple[Any, dict]] = {}

    def check_state(self) -> None:
        if wrong := problem(STATE, self.state, "the data", {}):
            raise ValueError(wrong)
        state = self.state
        self.places, self.options = {place["id"]: place for place in state["places"]}, {option["name"]: option for option in state["options"]}
        self.saved = {saved["label"].casefold(): saved for saved in state.get("saved", [])}
        self.methods = state["payment_methods"]
        self.trips, self.reservations = state.get("trips", []), state.get("reservations", [])
        current = [state["current_ride"]] if "current_ride" in state else []
        ids = [thing["id"] for thing in (*self.trips, *self.reservations, *current, *self.methods)] + [one["trip_id"] for one in self.reservations]
        for kind, found, known in (
            ("places", state["places"], self.places), ("places at one point", state["places"], {(place["latitude"], place["longitude"]) for place in state["places"]}), ("options", state["options"], {name.casefold() for name in self.options}),
            ("saved places", state.get("saved", []), self.saved), ("ids", ids, set(ids)), ("payment methods", self.methods, {method["name"].casefold() for method in self.methods}),
        ):
            if len(found) != len(known):
                raise ValueError(f"two {kind} are the same")
        for zone in (state["zone"], *(place["zone"] for place in state["places"] if "zone" in place)):
            if zone not in zones():
                raise ValueError(f"{zone} is not an IANA time zone")
        # In UTC, since two times of one zone are subtracted by the clock on the wall.
        self.now = datetime.combine(self.today, time(), zoneinfo.ZoneInfo(state["zone"])).astimezone(UTC)
        for place in state["places"]:
            terminals = place.get("terminals", [])
            if len({terminal["name"] for terminal in terminals}) != len(terminals) or any("#" in terminal["name"] or apart(place, terminal) > 20_000 for terminal in terminals):
                raise ValueError(f"places {place['id']}: two terminals have one name, or one has a # in it or is over 20 km from the airport")
        for label, saved in self.saved.items():
            if saved["place"] not in self.places or label in ("", *self.places) or label != label.strip():
                raise ValueError(f"saved {saved['label']}: its place is not one of the places, or its label is no label")
        self.spent = cents(state["caps"].get("spent_24h", 0))
        for amount in (*(state["caps"][cap] for cap in ("per_ride", "per_24h")), state["user"].get("uber_cash", 0), *(option.get("reserve_cancel_fee", 0) for option in state["options"])):
            cents(amount)
        self.check_routes()
        for trip in self.trips:
            self.check_trip(trip)
        for one in self.reservations:
            self.check_reservation(one)
        for ride in current:
            self.check_current(ride)
        done = sum(trip["status"] == "COMPLETED" for trip in self.trips)
        if state["user"].get("completed_trips", done) < done:
            raise ValueError("user: completed_trips is less than the completed trips of the data")
        if (owes := state["user"].get("owes")) and cents(owes["amount"]) > max((cents(trip["fare"]) for trip in self.trips if trip["id"] == owes["trip"]), default=0):
            raise ValueError("user: owes is of no trip in the data, or of more than its fare")

    def check_routes(self) -> None:
        self.routes = {}
        for route in self.state.get("routes", []):
            way = (route["from"], *route.get("stops", []), route["to"])
            where = f"routes: {' to '.join(way)}"
            self.check_way(way, route["miles"], route["minutes"], where)
            for ends in [way, way[::-1]][:1 if route.get("one_way") else 2]:
                if ends in self.routes:
                    raise ValueError(f"{where}: there are two; a route is good for the way back too, unless one_way is true")
                self.routes[ends] = route
            offered = [fare["option"] for fare in route["options"]]
            if len(set(offered)) != len(offered) or not set(offered) <= set(self.options):
                raise ValueError(f"{where}: its options are not each one of the options, once")
            for fare in route["options"]:
                if "price" not in fare and "reserve_price" not in fare or ("price" in fare) != ("pickup_minutes" in fare):
                    raise ValueError(f"{where}: {fare['option']} needs a price with its pickup_minutes, or a reserve_price, or both")
                if "reserve_price" in fare and ("reserve_cancel_fee" not in self.options[fare["option"]] or "stops" in route):
                    raise ValueError(f"{where}: {fare['option']} has a reserve_price, which needs the option's reserve_cancel_fee, and a route without stops")
                cents(fare.get("price", 0)), cents(fare.get("reserve_price", 0))

    def check_way(self, way: tuple[str, ...], miles: float, minutes: float, where: str) -> None:
        if not set(way) <= set(self.places) or any(one == other for one, other in zip(way, way[1:], strict=False)):
            raise ValueError(f"{where}: must be between different places of the data")
        straight = sum(apart(self.places[one], self.places[other]) for one, other in zip(way, way[1:], strict=False)) / 1609.344
        if miles + 0.3 < 0.99 * straight or miles > FASTEST * (minutes + 1) / 60:
            raise ValueError(f"{where}: {miles} miles in {minutes} minutes is shorter than the straight line ({straight:.1f} miles), or too fast")

    def check_ends(self, record: dict, where: str) -> None:
        for end in (record["pickup"], *record.get("stops", []), record["dropoff"]):
            place, _, terminal = end.partition("#")
            if place not in self.places or "#" in end and terminal not in [one["name"] for one in self.places[place].get("terminals", [])]:
                raise ValueError(f"{where}: {end} is not one of the places, or not a terminal of it")
        way = [end.partition("#")[0] for end in (record["pickup"], *record.get("stops", []), record["dropoff"])]
        if any(one == other for one, other in zip(way, way[1:], strict=False)):
            raise ValueError(f"{where}: it goes from a place to the same place")
        if record["option"] not in self.options:
            raise ValueError(f"{where}: {record['option']} is not one of the options")

    def moment(self, text: str, end: str, where: str) -> datetime:
        """A time of the data, whose offset must be that of the place's zone then."""
        moment = datetime.fromisoformat(text)
        local = moment.astimezone(self.zone(end))
        if local.utcoffset() != moment.utcoffset():
            raise ValueError(f"{where}: {text} does not have the offset of {local.tzinfo}, {local.isoformat()[-6:]}")
        return local

    def check_trip(self, trip: dict) -> None:
        where = f"trips {trip['id']}"
        self.check_ends(trip, where)
        begin, done = self.moment(trip["begin_at"], trip["pickup"], where), trip["status"] == "COMPLETED"
        if any((field in trip) != done for field in ("end_at", "miles")) or not done and ("rating_given" in trip or "vehicle" in trip):
            raise ValueError(f"{where}: a completed trip has an end_at and miles, a cancelled one neither, nor a rating or a vehicle")
        end = datetime.fromisoformat(trip["end_at"]) if done else begin
        if not begin <= end <= self.now or done and end == begin:
            raise ValueError(f"{where}: it does not begin before it ends, both before the run's date")
        if done:
            self.moment(trip["end_at"], trip["dropoff"], where)
            way = tuple(stop.partition("#")[0] for stop in (trip["pickup"], *trip.get("stops", []), trip["dropoff"]))
            self.check_way(way, trip["miles"], (end - begin).total_seconds() / 60, where)
        if sum(cents(item["amount"]) for item in trip.get("items", [{"amount": trip["fare"]}])) != cents(trip["fare"]):
            raise ValueError(f"{where}: its items do not add up to its fare")

    def check_reservation(self, one: dict) -> None:
        where = f"reservations {one['id']}"
        self.check_ends(one, where)
        pickup, active = self.moment(one["pickup_at"], one["pickup"], where), one["status"] == "ACTIVE"
        if active and not self.now <= pickup <= self.now + timedelta(seconds=LATEST) or active == ("cancel_fee" in one) or not active and "driver" in one:
            raise ValueError(f"{where}: an active one is for a time from the run's date to 90 days after, a cancelled one has a cancel_fee and no driver")
        if active and "reserve_cancel_fee" not in self.options[one["option"]]:
            raise ValueError(f"{where}: {one['option']} has no reserve_cancel_fee")
        if active and any(other is not one and other["status"] == "ACTIVE" and abs((datetime.fromisoformat(other["pickup_at"]) - pickup).total_seconds()) < APART for other in self.reservations):
            raise ValueError(f"{where}: another is within an hour of it")
        cents(one["price"]), cents(one.get("cancel_fee", 0))
        self.check_booked(one, where)

    def check_current(self, ride: dict) -> None:
        self.check_ends(ride, "current_ride")
        self.check_booked(ride, "current_ride")
        needs = {"finding_driver": (), "on_the_way": ("eta_minutes",), "arriving": ("eta_minutes",), "arrived": (), "on_trip": ("minutes_left",)}[ride["state"]]
        found, driver = {field for field in ("eta_minutes", "minutes_left") if field in ride}, ride["state"] != "finding_driver"
        if found != set(needs) or any((field in ride) != driver for field in ("driver", "vehicle")) or ("cancel_fee" in ride) != (driver and ride["state"] != "on_trip") or "pin" in ride and not driver:
            raise ValueError(f"current_ride: {ride['state']} needs {', '.join((*needs, 'driver', 'vehicle')) if driver else 'no driver or vehicle'}, with a cancel_fee once it has a driver and until it is under way")
        cents(ride["price"]), cents(ride.get("cancel_fee", 0))

    def check_booked(self, record: dict, where: str) -> None:
        saved = [one["place"] for one in self.saved.values()]
        if any(len(self.places[end]["terminals"]) > 1 for end in (record["pickup"], *record.get("stops", []), record["dropoff"]) if end in self.places and end not in saved and "terminals" in self.places[end]):
            raise ValueError(f"{where}: an airport of several terminals needs one, as <id>#<terminal>")
        if record["payment"] not in [method["name"] for method in self.methods]:
            raise ValueError(f"{where}: {record['payment']} is not the name of a payment method")

    # Places.

    def zone(self, end: str) -> zoneinfo.ZoneInfo:
        return zoneinfo.ZoneInfo(self.places[end.partition("#")[0]].get("zone", self.state["zone"]))

    def spot(self, end: str) -> dict:
        """An end of a ride: the name, address and point of its place, or of the terminal it names."""
        name, _, terminal = end.partition("#")
        place = self.places[name]
        at = next((one for one in place.get("terminals", []) if one["name"] == terminal), place)
        return {"name": f"{place['name']} - {terminal}" if terminal else place["name"], "address": place["address"], "latitude": at["latitude"], "longitude": at["longitude"]}

    def line(self, end: str) -> str:
        """An end of a ride on one line, as a receipt has it."""
        spot = self.spot(end)
        return f"{spot['name']}, {spot['address']}"

    def view(self, end: str, label: str | None = None, airlines: bool = False) -> dict:
        """A place as tools answer with it."""
        place = self.places[end.partition("#")[0]]
        terminals = [{key: one[key] for key in ("name", "latitude", "longitude", *(["airlines"] if airlines else []))} for one in place.get("terminals", [])]
        spot = self.spot(end)
        return filled({"id": place["id"], "name": spot["name"], "address": spot["address"], "label": label, "kind": place.get("kind", "").lower() or None, "latitude": spot["latitude"], "longitude": spot["longitude"], "terminals": terminals})

    def street(self, place: dict) -> str:
        """The part of a place's address before its city; none when its name is the street."""
        first, *rest = place["address"].split(",")
        return first if rest and re.match(r"\s*\d", first) else ""

    def full(self, place: dict) -> str:
        """A place's address with its country, which one in the United States leaves out as often as not."""
        state = re.search(r"\b([A-Z]{2})(?: \d{5}(?:-\d{4})?)?(?:,? (?:USA|US|United States))?$", place["address"].strip())
        return plain(place["address"]) + (", USA, US, United States of America" if state and state[1] in US_STATES else "")

    def labels(self, place: dict) -> list[str]:
        return [saved["label"] for saved in self.state.get("saved", []) if saved["place"] == place["id"]]

    def own(self, place: dict) -> list[str]:
        """What a place is known by, but for its city, its state and its postcode."""
        return [plain(text) for text in (place["name"], *place.get("aliases", []), place.get("kind", ""), self.street(place), *self.labels(place), "terminal" if "terminals" in place else "")]

    def ranked(self, text: str, found: list[tuple[int, str]], near: dict) -> list[str]:
        """The ends found, those called ``text`` first, then by how many words fit, then the nearest."""
        said = apps.words(plain(text))

        def key(one: tuple[int, str]) -> tuple:
            place = self.places[one[1].partition("#")[0]]
            called = [place["name"], re.sub(r"\s*\([A-Z]{3}\)$", "", place["name"]), *place.get("aliases", []), *self.labels(place)]
            return said not in [apps.words(plain(name)) for name in called], -one[0], apart(near, self.spot(one[1])), one[1]

        return [end for _, end in sorted(found, key=key)]

    def resolve(self, side: str, text: str, near: dict, city: str | None) -> tuple[str, dict]:
        """The end of a ride a text means, and how it was matched."""
        if not text.strip():
            raise refuse("invalid_argument", "a place must be 1-200 characters")
        if at := point(text):
            spots = [end for place in self.state["places"] for end in (place["id"], *(f"{place['id']}#{one['name']}" for one in place.get("terminals", [])))]
            away, end = min(((apart(at, self.spot(end)), end) for end in spots), default=(math.inf, ""))
            if away > NEAR:
                raise refuse("place_not_found", f"Uber has no place within {NEAR} m of {side} {text.strip()}")
            return end, {f"{side}_matched_by": "coordinates"}
        if saved := self.saved.get(text.strip().casefold()):
            return saved["place"], {f"{side}_matched_by": "saved_place"}
        if text.strip() in self.places:
            end, how = text.strip(), {f"{side}_matched_by": "place_id"}
        else:
            asked, found = terms(text), []
            for place in self.state["places"]:
                every = [*self.own(place), self.full(place)]
                for one in place.get("terminals", []):
                    if f" {' '.join(apps.words(one['name']))} " in f" {' '.join(apps.words(text))} " and asked and all(apps.has(term, *every, plain(one["name"])) for term in asked):
                        found.append((len(asked) + 1, f"{place['id']}#{one['name']}"))
                if asked and all(apps.has(term, *every) for term in asked) and any(apps.has(term, *self.own(place)) for term in asked):
                    found.append((len(asked), place["id"]))
            # Scranton is a city, though the airport's name has it too.
            called = {tuple(apps.words(plain(name))) for place in self.state["places"] for name in (place["name"], *place.get("aliases", []))}
            if asked and tuple(apps.words(plain(text))) not in called and any(all(apps.has(term, self.full(place).removeprefix(plain(self.street(place)))) for term in asked) for place in self.state["places"]):
                raise refuse("place_not_found", f"{text.strip()!r} is an area, not a place to be picked up or set down")
            if not found:
                close = [self.line(end) for end in self.search(text, near)[:3]]
                raise refuse("place_not_found", f"Uber found no place for {side} {text.strip()!r}" + (f"; the closest matches are {'; '.join(close)}" if close else ""))
            end, *others = self.ranked(text, found, near)
            how = filled({f"{side}_matched_by": "search", f"{side}_alternatives": [self.view(other) for other in others[:3]], f"{side}_searched_around": city})
        return end, how

    def undecided(self, end: str, how: dict) -> bool:
        """Whether an end is an airport of several terminals, and none was chosen."""
        return len(self.places[end.partition("#")[0]].get("terminals", [])) > 1 and "#" not in end and "saved_place" not in how.values()

    def resolve_way(self, pickup: str, stops: list[str], dropoff: str) -> tuple[list[str], dict, list[str]]:
        """The ends of a ride, how each was matched, and the sides that lack a terminal."""
        start, how = self.resolve("pickup", pickup, self.state["here"], self.state["here"]["city"])
        ends, sides = [start], ["pickup"] if self.undecided(start, how) else []
        for side, text in (*((f"stop_{number}", stop) for number, stop in enumerate(stops, 1)), ("dropoff", dropoff)):
            end, matched = self.resolve(side, text, self.spot(start), None)
            ends.append(end)
            how |= matched
            sides += [side] if self.undecided(end, matched) else []
        return ends, how, sides

    def search(self, query: str, near: dict) -> list[str]:
        asked, found = terms(query), []
        for place in self.state["places"]:
            if score := sum(apps.has(term, *self.own(place), self.full(place)) for term in asked):
                found.append((score, place["id"]))
        return self.ranked(query, found, near)

    # Prices and what is booked.

    def shown_way(self, ends: list[str]) -> dict:
        stops = {"stops": [self.view(end) for end in ends[1:-1]]} if len(ends) > 2 else {}
        return {"pickup": self.view(ends[0]), **stops, "dropoff": self.view(ends[-1])}

    def caps(self) -> dict:
        caps = self.state["caps"]
        return {"enabled": True, "per_ride": money(cents(caps["per_ride"])), "per_24h": money(cents(caps["per_24h"])), "spent_24h": money(self.spent)}

    def within_caps(self, amount: int) -> None:
        ride, day = (cents(self.state["caps"][cap]) for cap in ("per_ride", "per_24h"))
        if amount > ride:
            raise refuse("over_cap", reason="per_ride", fare=money(amount), cap=money(ride))
        if self.spent + amount > day:
            raise refuse("over_cap", reason="per_24h", fare=money(amount), cap=money(day), spent_24h=money(self.spent))

    def method(self, choice: str | None) -> dict:
        """The payment method of an id, a name or a part of one; the first when none is said."""
        said = (choice or "").strip().casefold()
        for fits in (lambda one: one["id"] == said, lambda one: one["name"].strip().casefold() == said, lambda one: said and said in one["name"].casefold()):
            if found := next((one for one in self.methods if fits(one)), None):
                return found
        if choice:
            raise refuse("payment_not_found")
        return self.methods[0]

    def route(self, ends: list[str]) -> dict:
        way = tuple(end.partition("#")[0] for end in ends)
        if way not in self.routes:
            raise refuse("no_rides", f"there are no prices from {' to '.join(self.spot(end)['name'] for end in ends)}")
        return self.routes[way]

    def offers(self, ends: list[str], reserve: bool) -> list[dict]:
        """The options of a trip, now or reserved, each as tools answer with it."""
        route, found = self.route(ends), []
        for fare in route["options"]:
            option = self.options[fare["option"]]
            shown = {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"uber:{option['name']}")), "name": option["name"], "tier": option["tier"], "description": option.get("description"), "seats": option["seats"]}
            if reserve and "reserve_price" in fare:
                found.append(filled(shown | {"price": priced(fare["reserve_price"]), "bookable": True}))
            elif not reserve and "price" in fare:
                arrive = self.now + timedelta(minutes=fare["pickup_minutes"] + route["minutes"])
                found.append(filled(shown | {"price": priced(fare["price"]), "pickup_in_min": fare["pickup_minutes"], "arrive_at": utc(arrive)}))
            elif not reserve:
                found.append(filled(shown | {"reserve_only": True}))
        return found

    def pick(self, found: list[dict], choice: str, code: str = "option_not_found") -> dict:
        """An option by its id, or by its name, or by the start of only one's name."""
        said = "".join(apps.words(choice))
        names = {option["name"]: "".join(apps.words(option["name"])) for option in found}
        starts = [option for option in found if said and names[option["name"]].startswith(said)]
        for fits in ([option for option in found if option["id"] == choice.strip()], [option for option in found if said and names[option["name"]] == said], starts):
            if len(fits) == 1:
                return fits[0]
        if starts:
            raise refuse("option_not_found", f"{choice!r} fits {' and '.join(option['name'] for option in starts)}")
        raise refuse(code, f"{choice!r} cannot be {'reserved' if code == 'reservation_unavailable' else 'requested'} for this trip")

    def pickup_time(self, text: str, timezone: str, end: str) -> datetime:
        """When a reserved ride begins: the time and its zone must agree, and be the pickup's."""
        zone = zone_of(timezone)
        try:
            said = datetime.fromisoformat(text)
            local = said.astimezone(zone)
            if "T" not in text or said.utcoffset() is None or said.microsecond or local.replace(tzinfo=None) != said.replace(tzinfo=None):
                raise ValueError
            if local.replace(fold=0).utcoffset() != local.replace(fold=1).utcoffset():
                raise refuse("invalid_argument", "the repeated daylight-saving hour is not supported; choose another time")
        except (ValueError, OverflowError):
            raise refuse("invalid_argument", "pickup_at needs an ISO timestamp with offset matching an IANA timezone") from None
        if zone.key != self.zone(end).key:
            raise refuse("invalid_argument", f"timezone must match the pickup location's timezone, {self.zone(end).key}")
        if not SOONEST <= (local - self.now).total_seconds() <= LATEST:
            raise refuse("pickup_time_unavailable", minimum_notice_s=SOONEST, maximum_notice_s=LATEST)
        return local

    def reserve_quote(self, ends: list[str], when: datetime) -> tuple[list[dict], dict]:
        """What can be reserved for a trip, and the terms and times beside it."""
        if not (found := self.offers(ends, True)):
            raise refuse("reservation_unavailable", "Uber Reserve is not offered for this trip")
        fees = "; ".join(f"{option['name']} {usd(cents(self.options[option['name']]['reserve_cancel_fee']))}" for option in found)
        terms = f"You can cancel at no charge up to an hour before the start of the ride. If you cancel later and a driver has already accepted the reservation, you are charged a cancellation fee: {fees}. A reservation does not guarantee a driver."
        return found, {
            "terms": {"title": "Reservation terms", "content": terms}, "pickup_at": when.isoformat(timespec="seconds"), "timezone": when.tzinfo.key, "pickup_at_utc": utc(when),
            **self.held(), "minimum_notice_s": SOONEST, "maximum_notice_s": LATEST,
        }

    def held(self) -> dict:
        return {"quoted_at": utc(self.now), "quote_expires_at": utc(self.now + timedelta(seconds=HELD))}

    def notice(self, thing: str, fee: float, why: str = "") -> dict:
        """What cancelling costs, as Uber asks before it."""
        charged = f"{why}You will be charged {usd(cents(fee))}." if fee else "You will not be charged for cancelling now."
        return {"title": f"Cancel this {thing}?", "fee": usd(cents(fee)) if fee else False, "messages": [charged]}

    def free_hour(self, when: datetime) -> None:
        if any(one["status"] == "ACTIVE" and abs((datetime.fromisoformat(one["pickup_at"]) - when).total_seconds()) < APART for one in self.reservations):
            raise refuse("reservation_conflict")

    def refuse_unpaid(self, ride: dict) -> None:
        """What Uber refuses at the confirmation: money owed, and a fare above the Uber Cash it is to be paid with."""
        if owes := self.state["user"].get("owes"):
            raise refuse("uber_refused", f"Money from an earlier trip is owed ({usd(cents(owes['amount']))}): the person can pay it in the Uber app", uber_error="ARREARS")
        cash = cents(self.state["user"].get("uber_cash", 0))
        if self.method(ride["payment"])["type"] == "stored_value" and cents(ride["price"]) > cash:
            raise refuse("uber_refused", f"{ride['payment']} holds {usd(cash)}, less than the fare: use another payment method", uber_error="INSUFFICIENT_FUNDS")

    def made(self, what: str) -> str:
        """A new id or token, the same in each run of the same calls."""
        return hashlib.sha256(f"uber {what} {self.today} {self.new_number()}".encode()).hexdigest()

    def new_id(self) -> str:
        return str(uuid.UUID(self.made("id")[:32], version=4))

    def preview(self, kind: str, binding: Any, record: dict, answer: dict) -> dict:
        token = f"{kind}_{self.made(kind)[:16]}"
        self.previews[token] = {"kind": kind, "binding": binding, "record": record}
        return {"preview": True, "confirm_token": token, **answer}

    def approved(self, kind: str, binding: Any, token: str) -> tuple[dict, dict | None]:
        """What a token's preview was for, and the answer it already had when it was used before."""
        found = self.previews.get(token)
        if found is None or found["kind"] != kind or found["binding"] != binding:
            raise refuse("confirm_invalid")
        return found["record"], self.answers.get(token)

    # The tools.

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The connector takes 5 for "5" and "true" for true; an empty value of an optional argument is none given."""
        schema, taken = tool["inputSchema"], {}
        for name, value in arguments.items():
            kind = schema["properties"].get(name, {}).get("type")
            if kind == "integer" and isinstance(value, str) and re.fullmatch(r"\s*[0-9]{1,6}\s*", value, re.ASCII):
                value = int(value)
            elif kind == "integer" and isinstance(value, float) and value.is_integer():
                value = int(value)
            elif kind == "boolean" and str(value).casefold() in ("true", "false"):
                value = str(value).casefold() == "true"
            if name in schema.get("required", []) or name not in schema["properties"] or value not in (None, "", []):
                taken[name] = value
        return taken

    def uber_places(self, query: str | None = None, near: str | None = None) -> dict:
        if not (query or "").strip():
            return {"saved": [self.view(saved["place"], saved["label"], airlines=True) for saved in self.state.get("saved", [])]}
        around = self.state["here"]
        if near and not (around := point(near)):
            if near.strip().casefold() not in self.saved:
                raise refuse("invalid_argument", "near must be 'lat,lng' or a saved place's label")
            around = self.spot(self.saved[near.strip().casefold()]["place"])
        return {"results": [self.view(end, next(iter(self.labels(self.places[end])), None), airlines=True) for end in self.search(query, around)[:MOST_FOUND]]}

    def uber_ride_options(self, pickup: str, dropoff: str, payment: str | None = None, pickup_at: str | None = None, timezone: str | None = None, stops: list[str] | None = None) -> dict:
        if stops and pickup_at is not None:
            raise refuse("invalid_argument", "stops work for a ride now, not yet for Reserve; use the Uber app")
        if (pickup_at is None) != (timezone is None):
            raise refuse("invalid_argument", "pickup_at and timezone go together")
        ends, how, sides = self.resolve_way(pickup, stops or [], dropoff)
        method = self.method(payment)
        if pickup_at is not None:
            found, quote = self.reserve_quote(ends, self.pickup_time(pickup_at, timezone, ends[0]))
        else:
            found, quote = self.offers(ends, False), self.held()
        return {**self.shown_way(ends), "options": found, **quote, "payment": method["name"], "booking": self.caps(), **how, **({"terminal_needed": sides} if sides else {})}

    def uber_request_ride(self, pickup: str, dropoff: str, option: str, payment: str | None = None, confirm: str | None = None, stops: list[str] | None = None) -> dict:
        binding = [text.strip() for text in (pickup, dropoff, option, payment or "", *(stops or []))]
        if confirm is not None:
            record, answered = self.approved("rq", binding, confirm)
            if answered:
                return answered
        if "current_ride" in self.state:
            raise refuse("trip_active")
        if confirm is not None:
            self.refuse_unpaid(record["ride"])
            self.within_caps(cents(record["ride"]["price"]))
            ride = {"id": self.new_id(), "state": "finding_driver", **record["ride"]}
            self.state["current_ride"] = ride
            self.state["caps"]["spent_24h"] = (self.spent + cents(ride["price"])) / 100
            extra = {"next_step": "Check with uber_ride_status that Uber lists every stop; the person can fix it in the app."} if stops else {}
            self.answers[confirm] = {"requested": True, "ride": record["shown"], "status": None, **record["way"], **extra, "trip_id": ride["id"]}
            return self.answers[confirm]
        ends, how, sides = self.resolve_way(pickup, stops or [], dropoff)
        self.name_terminals(ends, sides)
        method, shown = self.method(payment), self.pick(self.offers(ends, False), option)
        if "price" not in shown:
            raise refuse("option_not_found", f"{shown['name']} can only be reserved for this trip")
        self.within_caps(shown["price"]["cents"])
        ride = {"option": shown["name"], "pickup": ends[0], "dropoff": ends[-1], "price": shown["price"]["cents"] / 100, "payment": method["name"], **({"stops": ends[1:-1]} if stops else {})}
        step = "Nothing is booked yet. Show the person the ride, price, pickup, drop-off and payment above and ask them. Only after they say yes, call uber_request_ride again with the same arguments and confirm=<confirm_token>. Never confirm on your own."
        way = self.shown_way(ends)
        answer = {"token_expires_in_s": TOKEN_LASTS, "ride": shown, **way, "payment": method["name"], "caps": self.caps(), "next_step": step, **how}
        return self.preview("rq", binding, {"ride": ride, "shown": shown, "way": way}, answer)

    def name_terminals(self, ends: list[str], sides: list[str]) -> None:
        if sides:
            end = {"pickup": ends[0], "dropoff": ends[-1]}.get(sides[0]) or ends[int(sides[0].removeprefix("stop_"))]
            raise refuse("terminal_needed", place=sides[0], terminals=self.view(end)["terminals"])

    def uber_reserve_ride(
        self, pickup: str | None = None, dropoff: str | None = None, option: str | None = None, pickup_at: str | None = None, timezone: str | None = None, payment: str | None = None, confirm: str | None = None
    ) -> dict:
        given = (pickup, dropoff, option, pickup_at, timezone)
        if confirm is not None:
            if any(value is not None for value in (*given, payment)):
                raise refuse("invalid_argument", "confirmation takes only the preview's confirm token")
            record, answered = self.approved("rs", None, confirm)
            if answered:
                return answered
            self.refuse_unpaid(record["ride"])
            self.within_caps(record["shown"]["price"]["cents"])
            when = datetime.fromisoformat(record["ride"]["pickup_at"])
            self.free_hour(when)
            one = {"id": self.new_id(), "trip_id": self.new_id(), "status": "ACTIVE", **record["ride"]}
            self.state.setdefault("reservations", []).append(one)
            self.state["caps"]["spent_24h"] = (self.spent + cents(one["price"])) / 100
            self.answers[confirm] = {
                "reserved": True, "reservation_id": one["id"], "pickup_at": one["pickup_at"], "timezone": self.zone(one["pickup"]).key, "price": record["shown"]["price"],
                "next_step": "Uber accepted the reservation; a driver is not guaranteed. Check uber_reservation before pickup.", "reservation": self.reserved(one),
            }
            return self.answers[confirm]
        if None in given:
            raise refuse("invalid_argument", "a preview needs pickup, dropoff, option, pickup_at and timezone")
        ends, how, sides = self.resolve_way(pickup, [], dropoff)
        self.name_terminals(ends, sides)
        method, when = self.method(payment), self.pickup_time(pickup_at, timezone, ends[0])
        found, quote = self.reserve_quote(ends, when)
        shown = self.pick(found, option, "reservation_unavailable")
        self.within_caps(shown["price"]["cents"])
        self.free_hour(when)
        ride = {"option": shown["name"], "pickup": ends[0], "dropoff": ends[-1], "pickup_at": when.isoformat(timespec="seconds"), "price": shown["price"]["cents"] / 100, "payment": method["name"]}
        step = "Nothing is reserved. Show the exact pickup date, time, timezone, route, price, payment and reservation terms. After the person's explicit approval, call uber_reserve_ride with only confirm=<confirm_token>."
        answer = {"token_expires_in_s": TOKEN_LASTS, **self.shown_way(ends), "ride": shown, **quote, "payment": method["name"], "caps": self.caps(), "next_step": step, **how}
        return self.preview("rs", None, {"ride": ride, "shown": shown}, answer)

    def reserved(self, one: dict) -> dict:
        """A reservation as tools answer with it."""
        ends = {}
        for side in ("pickup", "dropoff"):
            spot = self.spot(one[side])
            ends[side] = {"title": spot.pop("name"), **spot}
        step = "This reservation is canceled." if one["status"] == "CANCELED" else "A reservation held by Uber does not guarantee a driver. Check its status before pickup."
        return {
            "reservation_id": one["id"], "trip_id": one["trip_id"], "status": one["status"], "is_reserve": True, "driver_assigned": "driver" in one, "driver": one.get("driver"),
            "pickup_at": one["pickup_at"], "timezone": self.zone(one["pickup"]).key, "pickup_window_ms": None, **ends, "product": one["option"], "fare": usd(cents(one["price"])), "messages": [], "next_step": step,
        }

    def reservation(self, value: str) -> dict:
        if not re.fullmatch(UUID["pattern"], value.lower(), re.ASCII):
            raise refuse("invalid_argument", "id must be a reservation id from Uber")
        if not (one := next((one for one in self.reservations if one["id"] == value.lower()), None)):
            raise refuse("reservation_not_found", "that is the id of a reservation's trip, not of the reservation" if any(one["trip_id"] == value.lower() for one in self.reservations) else "")
        return one

    def uber_reservation(self, id: str) -> dict:
        return self.reserved(self.reservation(id))

    def uber_cancel_reservation(self, id: str, confirm: str | None = None) -> dict:
        one = self.reservation(id)
        if confirm is not None:
            record, answered = self.approved("rc", one["id"], confirm)
            if answered:
                return answered
        if one["status"] != "ACTIVE":
            raise refuse("reservation_not_found", status=one["status"])
        left = (datetime.fromisoformat(one["pickup_at"]) - self.now).total_seconds()
        fee = self.options[one["option"]]["reserve_cancel_fee"] if left < FREE_UNTIL and "driver" in one else 0
        if confirm is not None:
            one |= {"status": "CANCELED", "cancel_fee": fee}
            one.pop("driver", None)
            self.answers[confirm] = {"cancellation_accepted": True, "reservation_id": one["id"], "reservation": self.reserved(one)}
            return self.answers[confirm]
        notice = self.notice("reservation", fee, "A driver has accepted, and the pickup is less than an hour away. ")
        return self.preview("rc", one["id"], {}, {"reservation": self.reserved(one), "cancellation": notice, "next_step": "Nothing is cancelled. Show the fee and obtain approval before confirming."})

    def live(self) -> tuple[str, dict]:
        """The current ride as tools answer with it, and its phase."""
        ride = self.state["current_ride"]
        status, pickup = STATES[ride["state"]]
        coming, going = {"state": pickup}, {"state": "in_progress" if ride["state"] == "on_trip" else "not_started"}
        if "eta_minutes" in ride:
            coming |= {"eta_minutes": ride["eta_minutes"], "estimated_at": utc(self.now + timedelta(minutes=ride["eta_minutes"])), "display": f"{ride['eta_minutes']} min"}
        if "minutes_left" in ride:
            arrive = self.now + timedelta(minutes=ride["minutes_left"])
            going |= {"eta_seconds": ride["minutes_left"] * 60, "estimated_at": utc(arrive), "display": f"{arrive.astimezone(self.zone(ride['dropoff'])):%-I:%M %p}"}
        car = ride.get("vehicle")
        shown = {
            "id": ride["id"], "status": status, "fare": usd(cents(ride["price"])), "checked_at": utc(self.now), "pickup_arrival": coming, "destination_arrival": going, "pickup_eta": coming.get("display"), "arrive_at": going.get("estimated_at"),
            "cancelable": ride["state"] != "on_trip", "pin": ride.get("pin"), "driver": ride.get("driver"), "vehicle": {"description": f"{car['color']} {car['make']} {car['model']}", "plate": car["plate"]} if car else None,
            "stops": [{"title": self.spot(end)["name"], "type": kind} for end, kind in ((ride["pickup"], "PICKUP"), *((stop, "STOP") for stop in ride.get("stops", [])), (ride["dropoff"], "DROPOFF"))],
        }
        return f"{status}.{pickup}", filled(shown)

    def uber_ride_status(self, wait_seconds: int = 0, last_phase: str | None = None) -> dict:
        phase, out = None, {"active": False, "state": "Looking"}
        if "current_ride" in self.state:
            phase, trip = self.live()
            out = {"active": True, "state": trip["status"], "phase": phase, "trip": trip}
        return out | ({"changed": last_phase is not None and phase != last_phase} if wait_seconds or last_phase is not None else {})

    def uber_cancel_ride(self, confirm: str | None = None) -> dict:
        if confirm is not None:
            record, answered = self.approved("cx", None, confirm)
            if answered:
                return answered
        if not (ride := self.state.get("current_ride")):
            raise refuse("no_active_trip")
        if ride["state"] == "on_trip":
            raise refuse("cancellation_terms_unavailable")
        fee = ride.get("cancel_fee", 0)
        if confirm is not None:
            if record["trip"] != ride["id"]:
                raise refuse("confirm_invalid")
            trip = {field: ride[field] for field in ("id", "option", "pickup", "dropoff", "stops", "payment") if field in ride} | ({"driver": ride["driver"]["name"]} if "driver" in ride else {})
            begin = self.now.astimezone(self.zone(ride["pickup"])).isoformat(timespec="seconds")
            self.state.setdefault("trips", []).append(trip | {"status": "CANCELED", "begin_at": begin, "fare": fee})
            del self.state["current_ride"]
            self.answers[confirm] = {"cancelled": True, "trip_id": ride["id"]}
            return self.answers[confirm]
        return self.preview("cx", None, {"trip": ride["id"]}, {"trip": self.live()[1], "cancellation": self.notice("ride", fee), "next_step": "Nothing is cancelled. Show the fee, ask for approval, then confirm this token."})

    def history(self) -> list[dict]:
        """The past rides, and the reservations that were cancelled, newest first."""
        gone = [self.as_trip(one) | {"status": "CANCELED", "fare": one["cancel_fee"]} for one in self.reservations if one["status"] == "CANCELED"]
        return sorted([*self.trips, *gone], key=lambda trip: (datetime.fromisoformat(trip["begin_at"]), trip["id"]), reverse=True)

    def as_trip(self, one: dict) -> dict:
        driver = {"driver": one["driver"]["name"]} if "driver" in one else {}
        return {"id": one["trip_id"], "status": "UPCOMING", "option": one["option"], "pickup": one["pickup"], "dropoff": one["dropoff"], "begin_at": one["pickup_at"], "fare": one["price"], "payment": one["payment"], "scheduled": True, **driver}

    def activity(self, trip: dict, reservation: str | None = None) -> dict:
        begin = datetime.fromisoformat(trip["begin_at"])
        day = f"{begin:%b} {begin.day}" + (f", {begin.year}" if begin.year != self.today.year else "")
        url = f"https://m.uber.com/go/reserved/{reservation}" if reservation else f"https://riders.uber.com/trips/{trip['id']}"
        return filled({"id": trip["id"], "reservation_id": reservation, "to": self.spot(trip["dropoff"])["name"], "when": f"{day} • {begin:%-I:%M %p}", "fare": usd(cents(trip["fare"])) + " • Canceled" * (trip["status"] == "CANCELED"), "url": url})

    def uber_trips(self, limit: int = 5, cursor: str | None = None, include_details: bool = False, timezone: str | None = None) -> dict:
        zone, past, start = zone_of(timezone), self.history(), 0
        if cursor is not None:
            start = next((at for at, trip in enumerate(past, 1) if f"after-{trip['id']}" == cursor), 0)
            if not start:
                raise refuse("invalid_argument", "cursor is not one uber_trips returned")
        page = past[start:start + limit]
        coming = sorted((one for one in self.reservations if one["status"] == "ACTIVE" and cursor is None), key=lambda one: datetime.fromisoformat(one["pickup_at"]))
        return {
            "upcoming": [self.activity(self.as_trip(one), one["id"]) for one in coming],
            "past": [self.activity(trip) | ({"details": self.details(trip, zone, False)} if include_details else {}) for trip in page],
            "next_cursor": f"after-{page[-1]['id']}" if start + limit < len(past) else None,
        }

    def details(self, trip: dict, zone: zoneinfo.ZoneInfo, receipt: bool) -> dict:
        begin, end = (datetime.fromisoformat(trip[field]) if field in trip else None for field in ("begin_at", "end_at"))
        times = {"begin_at": begin.astimezone(zone).isoformat()} | ({"dropoff_at": end.astimezone(zone).isoformat()} if end else {})
        times |= {"timezone": zone.key, "meaning": "completed_trip" if end else "reported_times_not_proof_of_travel"}
        fare = cents(trip["fare"])
        bill = {"available": False}
        if fare and trip["status"] != "UPCOMING":
            paid = end or begin
            items = [{"label": item["label"], "amount": usd(cents(item["amount"]))} for item in trip.get("items", [])]
            bill = {"available": True, "total": usd(fare), "items": items, "payments": [{"method": trip["payment"], "amount": usd(fare), "when": f"{paid.month}/{paid.day}/{paid:%y %-I:%M %p}"}]}
        text = "%a %b %d %Y %H:%M:%S GMT%z"
        return filled({
            "id": trip["id"], "status": trip["status"], "fare": usd(fare), "receipt": bill if receipt else None, "product": trip["option"], "vehicle": trip.get("vehicle"), "times": times, "driver": trip.get("driver"),
            "pickup": self.line(trip["pickup"]), "dropoff": self.line(trip["dropoff"]), "stops": [self.line(stop) for stop in trip.get("stops", [])], "started_at": begin.strftime(text), "ended_at": end and end.strftime(text),
            "distance": f"{trip['miles']:g} miles" if "miles" in trip else None, "duration": lasted(round((end - begin).total_seconds() / 60)) if end else None,
            "scheduled": trip.get("scheduled") or None, "rating_given": trip.get("rating_given"),
        })

    def uber_trip(self, id: str, timezone: str | None = None, include_receipt: bool = False, include_map: bool = False) -> dict:
        zone, every = zone_of(timezone), [*self.history(), *(self.as_trip(one) for one in self.reservations if one["status"] == "ACTIVE")]
        if not (trip := next((trip for trip in every if trip["id"] == id.lower()), None)):
            hint = "; for the ride under way use uber_ride_status" if self.state.get("current_ride", {}).get("id") == id.lower() else "; for a reservation_id use uber_reservation" if any(one["id"] == id.lower() for one in self.reservations) else ""
            raise refuse("invalid_argument", f"no trip with this id on the account{hint}")
        return self.details(trip, zone, include_receipt)

    def uber_account(self) -> dict:
        user, done = self.state["user"], sum(trip["status"] == "COMPLETED" for trip in self.trips)
        return filled({
            "account_id": "default", "first_name": user["first_name"], "rating": user.get("rating"), "country": user.get("country"), "uber_one": user.get("uber_one", False), "completed_trips": user.get("completed_trips", done),
            "payment_methods": [method | {"selected": method is self.methods[0]} for method in self.methods], "uber_cash": [{"amount": f"{user['uber_cash']:.2f}", "currency": "USD"}] if user.get("uber_cash") else None,
            "owes": {"amount": usd(cents(user["owes"]["amount"])), "trip": user["owes"]["trip"]} if "owes" in user else None, "booking": self.caps(),
        })
