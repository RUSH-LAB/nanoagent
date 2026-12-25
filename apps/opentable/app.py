"""OpenTable, through the connector opentable-mcp.

The tools and texts (connector.json) are those of https://github.com/chrischall/opentable-mcp at 74463568 (version 1.5.1, MIT, see
LICENSE), which works in the person's signed-in browser; OpenTable has no MCP server of its own for diners. Left out: its
health check; ``view``, which strips pictures; ``database_region``, since all restaurants here are of one region; and
``confirmToken`` with the sentences on it: the connector asks the person to approve each booking, change and cancellation, and here
they always do. Its notes on its browser are left out too, and two sentences of ours say which times and places are listed.

As in the connector: a slot is named by its ``reservation_token`` and ``slot_hash``; one that needs a card is booked only with the
token of a preview, which shows the policy; a reservation is changed only with the token of its own preview, and keeps its
number; what is charged at booking (a deposit, a prepaid experience) and a restaurant that is only listed cannot be booked.
Slots are shown from 1110 minutes before the time asked for until 325 after it.

OpenTable's help pages show nothing without a browser. These rules are from what a search engine quoted of them on 2026-12-25,
under https://help.opentable.com/s/article/:

  * How-do-I-make-a-reservation-1505260085031: "Diners will not be able to make a new reservation within 2.5 hours of an existing
    reservation on the same diner account". The connector speaks of the same day, but refuses only what OpenTable reports;
  * How-do-I-view-change-or-cancel-a-reservation: a restaurant sets how long before it a reservation can be cancelled; after that
    the person has to contact the restaurant.

Not documented, and so ours:

  * "now" is midnight, at the start of the run's date, at every restaurant; all times are the restaurant's. Since the clock stands
    still, no token expires, and a preview holds no table;
  * the 2.5 hours are between the restaurants' own clocks, and exactly 2.5 hours apart is allowed. A reservation without a card can be changed or cancelled until its time, and one with a card
    until its policy's hours before. No fee is ever charged here;
  * slots are those of the date asked for only. A table is given back by a cancellation or a change. The table of a reservation of
    the person's own stays among the slots, marked ``held_by_reservation``, so that the number of people can be changed;
  * a search wants a word of ``term`` in the name, cuisine, style, description, dining areas, neighborhood or city, and all words of
    ``location`` in the neighborhood, city or metro, or, when no place has them there, with the state, with the address, or with both,
    or else its whole neighborhood, city or metro in ``location``; those with more words come first, then those with them in the
    name or cuisine, then the nearest to ``latitude`` and ``longitude``, then in the data's order. The first 25 are shown;
  * a new reservation is CONFIRMED at once, where the connector says Pending; upcoming are the CONFIRMED ones from now on, and past
    all others. An experience is booked at the time of its slot, whose policy holds;
  * a reservation also shows its policy and dining area, and a restaurant its dining areas and experiences. What a case does not say
    about a restaurant is not shown;
  * removing a restaurant that is not a favorite is refused.

The data: ``user`` (USER), maybe ``cards`` (``brand``, ``last4``, ``expiry_month``, ``expiry_year``, ``is_default``), ``favorites`` (ids),
``reservations`` (RESERVATION) and ``restaurants``: RESTAURANT names all they may say. ``slug`` is the end of the address; ``listing_only``
true when OpenTable takes no reservations there. For the others:

  * ``dining_areas``: ``dining_area_id``, ``name`` and ``table_category``: default, bar, highTop or outdoor;
  * ``policies`` by name: ``type`` Hold or Deposit, ``amount_usd``, ``per_person``, ``notice_hours``;
  * ``experiences``: ``experience_id``, ``name``, ``type_enum``, ``description``, ``price_per_cover``, null when nothing is paid ahead;
  * ``availability``, the tables the person can have: ``date``, ``times`` and ``party``, the smallest and largest; maybe ``tables`` at each
    time (1), ``seating`` (default), ``points`` (100), ``policy``, a name, and ``experience_ids``, one of which must be booked. A CONFIRMED
    reservation holds one of the tables of its date, time, dining area (else a default one) and number of people, so count its
    table in; when there are none such, its table is not given back;
  * ``menus``: ``title`` and ``sections`` of ``items``, their ``price`` text, such as "18.00"; or only ``menu_url``.
"""

import hashlib
import json
import math
import re
from datetime import date, datetime, timedelta
from typing import Any

from apps import has, hits, problem, terms, App, ToolError

BEFORE, AFTER = timedelta(minutes=1110), timedelta(minutes=325)
APART = timedelta(hours=2, minutes=30)
MOST_FOUND, MENU_ITEMS, MENU_CHARACTERS = 25, 20, 8500
SITE = "https://www.opentable.com"
# Words of a search that name no kind of restaurant.
IDLE = {
    *("a", "an", "and", "at", "best", "by", "dining", "dinner", "eat", "food", "for", "good", "in", "me", "near", "nearby", "of", "or"),
    *("place", "places", "restaurant", "restaurants", "table", "the", "to", "with", "area", "city", "usa"),
}
ALIKE = {"barbecue": "bbq", "barbeque": "bbq", "steakhouse": "steak"}
STATES = dict(pair.split(":") for pair in (
    "AL:Alabama AK:Alaska AZ:Arizona AR:Arkansas CA:California CO:Colorado CT:Connecticut DE:Delaware DC:District_of_Columbia FL:Florida GA:Georgia HI:Hawaii "
    "ID:Idaho IL:Illinois IN:Indiana IA:Iowa KS:Kansas KY:Kentucky LA:Louisiana ME:Maine MD:Maryland MA:Massachusetts MI:Michigan MN:Minnesota MS:Mississippi "
    "MO:Missouri MT:Montana NE:Nebraska NV:Nevada NH:New_Hampshire NJ:New_Jersey NM:New_Mexico NY:New_York NC:North_Carolina ND:North_Dakota OH:Ohio OK:Oklahoma "
    "OR:Oregon PA:Pennsylvania RI:Rhode_Island SC:South_Carolina SD:South_Dakota TN:Tennessee TX:Texas UT:Utah VT:Vermont VA:Virginia WA:Washington "
    "WV:West_Virginia WI:Wisconsin WY:Wyoming"
).replace("_", "\u00a0").split(" "))

TEXT, SOME, FLAG = {"type": "string"}, {"type": "string", "pattern": r"\S"}, {"type": "boolean"}
COUNT, NUMBER = {"type": "integer", "minimum": 0, "maximum": 10**9}, {"type": "integer", "minimum": 1, "maximum": 10**9}
DAY, CLOCK = {"type": "string", "pattern": "^20[0-9]{2}-[0-9]{2}-[0-9]{2}$"}, {"type": "string", "pattern": "^([01][0-9]|2[0-3]):[0-5][0-9]$"}
SEATING = {"type": "string", "enum": ["default", "bar", "highTop", "outdoor"]}
PRICE = {"type": "string", "pattern": r"^[0-9]{1,6}\.[0-9]{2}$"}


def of(items: dict[str, Any], **limits: int) -> dict[str, Any]:
    return {"type": "array", "items": items, **limits}


def shape(required: dict[str, Any], optional: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


PLACE = {"address": SOME, "city": SOME, "state": SOME, "postal_code": SOME}
POLICY = shape({"type": {"type": "string", "enum": ["Hold", "Deposit"]}, "amount_usd": NUMBER, "per_person": FLAG, "notice_hours": COUNT})
SLOT = shape({"date": DAY, "times": of(CLOCK, minItems=1), "party": of(NUMBER, minItems=2, maxItems=2)}, {"tables": COUNT, "seating": SEATING, "points": COUNT, "policy": SOME, "experience_ids": of(NUMBER, minItems=1)})
ITEM = shape({"title": SOME}, {"description": TEXT, "price": PRICE, "variations": of(shape({"title": SOME, "price": PRICE}))})
MENU = shape({"title": SOME, "sections": of(shape({"title": SOME, "items": of(ITEM)}, {"description": TEXT}))}, {"description": TEXT})
# What a search shows of a restaurant, and what only its page does.
LISTED = {
    **{key: SOME for key in ("neighborhood", "price_band", "dining_style", "description", "phone", "top_review")},
    **{"rating": {"type": "number", "minimum": 1, "maximum": 5}, "review_count": COUNT, "recent_reservations": COUNT},
    **{"latitude": {"type": "number", "minimum": -90, "maximum": 90}, "longitude": {"type": "number", "minimum": -180, "maximum": 180}},
}
DETAILS = {
    **{key: SOME for key in ("metro", "dress_code", "executive_chef", "hours_of_operation", "parking_details", "public_transit", "cross_street", "website")},
    **{"cuisines": of(SOME), "payment_options": of(SOME), "additional_details": of(SOME), "metro_id": NUMBER, "max_advance_days": NUMBER, "max_party_size": NUMBER},
}
RESTAURANT = shape(
    {"restaurant_id": NUMBER, "slug": {"type": "string", "pattern": "^[a-z0-9-]*[a-z][a-z0-9-]*$"}, "name": SOME, "cuisine": SOME, **PLACE},
    {
        **LISTED,
        **DETAILS,
        **{"listing_only": FLAG, "terms": SOME, "menus": of(MENU), "menu_url": SOME, "availability": of(SLOT)},
        "dining_areas": of(shape({"dining_area_id": NUMBER, "name": SOME, "table_category": SEATING})),
        "policies": {"type": "object", "additionalProperties": POLICY},
        "experiences": of(shape({"experience_id": NUMBER, "name": SOME, "type_enum": SOME, "description": TEXT, "price_per_cover": {"type": ["number", "null"], "exclusiveMinimum": 0}})),
    },
)
RESERVATION = shape(
    {
        **{"confirmation_number": NUMBER, "security_token": SOME, "restaurant_id": NUMBER, "date": DAY, "time": CLOCK, "party_size": NUMBER},
        "status": {"type": "string", "enum": ["CONFIRMED", "COMPLETED", "CANCELLED", "NO_SHOW"]},
    },
    {"points": COUNT, "dining_area_id": NUMBER, "policy": SOME, "experience_id": NUMBER},
)
USER = shape({"first_name": SOME, "last_name": SOME, "email": SOME}, {"mobile_phone": SOME, "home_phone": SOME, "points": COUNT, "metro": SOME, "country_id": SOME, "member_since": DAY, "is_vip": FLAG})
CARD = shape({"brand": SOME, "last4": {"type": "string", "pattern": "^[0-9]{4}$"}, "expiry_month": {"type": "integer", "minimum": 1, "maximum": 12}, "expiry_year": {"type": "integer", "minimum": 2000, "maximum": 2100}}, {"is_default": FLAG})
STATE = shape({"user": USER, "restaurants": of(RESTAURANT)}, {"cards": of(CARD), "favorites": of(NUMBER), "reservations": of(RESERVATION)})


def moment(day: str, clock: str) -> datetime:
    return datetime.fromisoformat(f"{day}T{clock}")


def is_day(day: str) -> bool:
    try:
        return not problem(DAY, day, "it", {}) and bool(date.fromisoformat(day))
    except ValueError:
        return False


def mark(*parts: Any) -> str:
    """What stands for ``parts`` in a token."""
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


def link(restaurant: dict[str, Any]) -> str:
    return f"{SITE}/r/{restaurant['slug']}"


def by_id(rows: list[dict[str, Any]], what: str, key: str) -> dict[Any, dict[str, Any]]:
    table = {row[key]: row for row in rows}
    if len(table) != len(rows):
        raise ValueError(f"{what}: two have the same {key}")
    return table


def alike(text: str) -> str:
    return re.sub(rf"\b({'|'.join(ALIKE)})s?\b", lambda found: ALIKE[found[1].casefold()], text, flags=re.IGNORECASE)


def told(policy: dict[str, Any], late: bool = False) -> str:
    """A policy in words; ``late`` when its hours have begun already."""
    amount, hours = f"${policy['amount_usd']}{' per person' if policy['per_person'] else ''}", policy["notice_hours"]
    until = f"until {hours} hours before the reservation" if hours else "until the time of the reservation"
    until += ", which has passed already: this reservation cannot be changed or cancelled online at all" if late else ""
    if policy["type"] == "Deposit":
        return f"A deposit of {amount} is charged at booking. The reservation can be changed or cancelled online {until}."
    return f"A credit card is required to hold this reservation. It can be changed or cancelled online {until}. A later cancellation or a no-show is charged {amount}."


def distance(restaurant: dict[str, Any], latitude: float, longitude: float) -> float:
    """How far away a restaurant is, in kilometres; one whose place is not known is the farthest."""
    if "latitude" not in restaurant or "longitude" not in restaurant:
        return math.inf
    here, there = (tuple(map(math.radians, place)) for place in ((latitude, longitude), (restaurant["latitude"], restaurant["longitude"])))
    half = math.sin((there[0] - here[0]) / 2) ** 2 + math.cos(here[0]) * math.cos(there[0]) * math.sin((there[1] - here[1]) / 2) ** 2
    return 12742 * math.asin(math.sqrt(min(half, 1)))


class OpenTable(App):
    def check_state(self) -> None:
        if wrong := problem(STATE, self.state, "the data", {}):
            raise ValueError(wrong)
        state, self.now = self.state, datetime.combine(self.today, datetime.min.time())
        self.restaurants = by_id(state["restaurants"], "restaurants", "restaurant_id")
        by_id(state["restaurants"], "restaurants", "slug")
        self.reservations = by_id(state.get("reservations", []), "reservations", "confirmation_number")
        if len(set(state.get("favorites", []))) != len(state.get("favorites", [])) or set(state.get("favorites", [])) - set(self.restaurants):
            raise ValueError("favorites: each must be the id of a restaurant, and only once")
        if sum(card.get("is_default", False) for card in state.get("cards", [])) > 1:
            raise ValueError("cards: only one can be the default")
        since = state["user"].get("member_since", str(self.today))
        if not is_day(since) or since > str(self.today):
            raise ValueError(f"user: member_since is no day, or after the run's date: {since}")
        self.slots: dict[int, dict[str, dict[str, Any]]] = {}
        for restaurant in state["restaurants"]:
            self.slots[restaurant["restaurant_id"]] = self.read_slots(restaurant)
        by_id(state.get("reservations", []), "reservations", "security_token")
        for one in self.reservations.values():
            self.check_reservation(one)
            if self.upcoming(one) and (slot := self.slot_of(one)):
                slot["held_by"].append(one["confirmation_number"])
                if len(slot["held_by"]) > slot["tables"]:
                    raise ValueError(f"reservation {one['confirmation_number']}: the availability of its restaurant has no table left for it on {one['date']} at {one['time']}")
        ahead = sorted((moment(one["date"], one["time"]), one["confirmation_number"]) for one in self.reservations.values() if self.upcoming(one))
        for (before, first), (after, second) in zip(ahead, ahead[1:]):
            if after - before < APART:
                raise ValueError(f"reservations {first} and {second} are less than 2.5 hours apart")

    def read_slots(self, restaurant: dict[str, Any]) -> dict[str, dict[str, Any]]:
        """A restaurant's slots by their hash, its data being consistent."""
        what = f"restaurant {restaurant['restaurant_id']}"
        areas = by_id(restaurant.get("dining_areas", []), f"{what}: dining_areas", "dining_area_id")
        offered = by_id(restaurant.get("experiences", []), f"{what}: experiences", "experience_id")
        by_id([{"title": menu["title"].strip().casefold()} for menu in restaurant.get("menus", [])], f"{what}: menus", "title")
        slots: dict[str, dict[str, Any]] = {}
        if restaurant.get("listing_only") and restaurant.get("availability"):
            raise ValueError(f"{what}: it is only listed, and so has no availability")
        for number, row in enumerate(restaurant.get("availability", [])):
            row_is, seating, (least, most) = f"{what}: availability {number + 1}", row.get("seating", "default"), row["party"]
            rooms = [key for key, area in areas.items() if area["table_category"] == seating]
            if not rooms:
                raise ValueError(f"{row_is}: no dining area has the table_category {seating}")
            if "policy" in row and row["policy"] not in restaurant.get("policies", {}):
                raise ValueError(f"{row_is}: there is no policy {row['policy']}")
            if unknown := set(row.get("experience_ids", [])) - set(offered):
                raise ValueError(f"{row_is}: no such experiences: {sorted(unknown)}")
            if not least <= most <= restaurant.get("max_party_size", most):
                raise ValueError(f"{row_is}: party must be the smallest and the largest, at most the restaurant's max_party_size")
            if (days := (date.fromisoformat(row["date"]) - self.today).days) < 0 or days > restaurant.get("max_advance_days", days):
                raise ValueError(f"{row_is}: {row['date']} is before the run's date, or farther ahead than max_advance_days")
            for clock in row["times"]:
                key = str(int(mark(restaurant["restaurant_id"], number, row["date"], clock)[:8], 16))
                if any(slot["date"] == row["date"] and slot["time"] == clock and slot["seating"] == seating and slot["party"][0] <= most and least <= slot["party"][1] for slot in slots.values()):
                    raise ValueError(f"{row_is}: {clock} is there twice for the same number of people and seating")
                slots[key] = {**row, "time": clock, "seating": seating, "rooms": rooms, "slot_hash": key, "reservation_token": "sat_" + mark("slot", restaurant["restaurant_id"], key)[:32], "tables": row.get("tables", 1), "held_by": []}
        return slots

    def check_reservation(self, one: dict[str, Any]) -> None:
        what, restaurant = f"reservation {one['confirmation_number']}", self.restaurants.get(one["restaurant_id"])
        if restaurant is None:
            raise ValueError(f"{what}: there is no restaurant {one['restaurant_id']}")
        for key, there in {"dining_area_id": "dining_areas", "experience_id": "experiences"}.items():
            if key in one and one[key] not in [row[key] for row in restaurant.get(there, [])]:
                raise ValueError(f"{what}: its restaurant has no such {key}")
        if "policy" in one and one["policy"] not in restaurant.get("policies", {}):
            raise ValueError(f"{what}: its restaurant has no policy {one['policy']}")
        when = moment(one["date"], one["time"])
        if (one["status"] == "CONFIRMED" and when < self.now) or (one["status"] in ("COMPLETED", "NO_SHOW") and when >= self.now):
            raise ValueError(f"{what}: it cannot be {one['status']} on {one['date']} at {one['time']}, the run starting at {self.now}")
        if one["status"] == "CONFIRMED":
            if restaurant.get("listing_only") or one["party_size"] > restaurant.get("max_party_size", one["party_size"]) or (when.date() - self.today).days > restaurant.get("max_advance_days", 10**6):
                raise ValueError(f"{what}: its restaurant is only listed, or takes no reservation for so many people or so far ahead")

    def slot_of(self, one: dict[str, Any]) -> dict[str, Any] | None:
        """The slot whose table a reservation holds."""
        rooms = {area["dining_area_id"]: area["table_category"] for area in self.restaurants[one["restaurant_id"]].get("dining_areas", [])}
        seating = rooms.get(one.get("dining_area_id"), "default")
        return next((
            slot for slot in self.slots[one["restaurant_id"]].values()
            if (slot["date"], slot["time"], slot["seating"]) == (one["date"], one["time"], seating) and slot["party"][0] <= one["party_size"] <= slot["party"][1]
        ), None)

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """An optional argument left empty counts as not given."""
        needed = tool["inputSchema"].get("required", [])
        return {key: value for key, value in arguments.items() if key in needed or value not in (None, []) and not (isinstance(value, str) and problem(SOME, value, key, {}))}

    def restaurant(self, restaurant_id: Any) -> dict[str, Any]:
        """The restaurant with an id, slug, path or address."""
        found = self.restaurants.get(restaurant_id) if isinstance(restaurant_id, int) else None
        if isinstance(restaurant_id, str):
            path = re.fullmatch(r"(?:https?://(?:www\.)?opentable\.com)?/*(?:r/|restaurant/profile/)?([^/?#\s]+)/*(?:[?#].*)?", restaurant_id.strip(), re.IGNORECASE)
            asked = path[1].casefold() if path else ""
            found = next((row for key, row in self.restaurants.items() if asked in (str(key), row["slug"])), None)
        if found is None:
            raise ToolError(f"No OpenTable restaurant detail page found for {json.dumps(restaurant_id, ensure_ascii=False)}. Pass the restaurant_id or the exact \"url\" from opentable_search_restaurants.")
        return found

    # Restaurants.

    def opentable_search_restaurants(self, term: str = "", location: str = "", date: str = "", time: str = "", party_size: int = 2, latitude: float | None = None, longitude: float | None = None, metro_id: int | None = None) -> dict[str, Any]:
        self.check_when(date or str(self.today), time or "19:00")
        if (latitude is None) != (longitude is None):
            raise ToolError("latitude and longitude go together: give both or neither")
        if [text for text in (term, location) if text and not terms(text)]:
            raise ToolError("term and location must be words to search for")
        asked, where = (" ".join(word for word in terms(alike(text)) if word.casefold() not in IDLE) for text in (term, location))
        places, states = {}, {}
        for key, row in self.restaurants.items():
            places[key] = [row["city"], *(row.get(name, "") for name in ("neighborhood", "metro"))]
            states[key] = [row["address"], row["postal_code"], row["state"], STATES.get(row["state"], "")]
        tries = ({key: [*places[key], *states[key][first:last]] for key in places} for first, last in ((0, 0), (2, 4), (0, 2), (0, 4)))
        near = next((found for texts in tries if (found := {key for key, row in texts.items() if hits(where, *row) == len(terms(where))})), set())
        if not near:
            named = {key: sum(has(f'"{name}"', location) for name in {name.casefold() for name in row if name}) for key, row in places.items()}
            near = {key for key, count in named.items() if count and count == max(named.values())}
        found = []
        for restaurant in self.restaurants.values():
            key, name, kinds = restaurant["restaurant_id"], alike(restaurant["name"]), [alike(kind) for kind in (restaurant["cuisine"], *restaurant.get("cuisines", []))]
            about = [*places[key], *(alike(restaurant.get(word, "")) for word in ("dining_style", "description")), *restaurant.get("additional_details", [])]
            about += [word for area in restaurant.get("dining_areas", []) for word in (area["name"], area["table_category"])]
            fit = hits(asked, name, *kinds, *about)
            if key not in near or metro_id not in (None, restaurant.get("metro_id")) or asked and not fit:
                continue
            away = 0.0 if latitude is None else distance(restaurant, latitude, longitude)
            found.append(((-fit, -hits(asked, name, *kinds), away), restaurant))
        ranked = [restaurant for _, restaurant in sorted(found, key=lambda row: row[0])]
        shown = [
            {
                **{key: row[key] for key in ("restaurant_id", "name", "cuisine", *PLACE, *LISTED) if key in row},
                **{"instant_bookable": not row.get("listing_only", False), "url": link(row)},
            }
            for row in ranked[:MOST_FOUND]
        ]
        return {"meta": {"term": " ".join(filter(None, (term, location))), "total_count": len(ranked), "returned_count": len(shown)}, "restaurants": shown}

    def opentable_get_restaurant(self, restaurant_id: str | int) -> dict[str, Any]:
        row = self.restaurant(restaurant_id)
        listed = row.get("listing_only", False)
        return {
            **{"restaurant_id": row["restaurant_id"], "name": row["name"], "primary_cuisine": row["cuisine"]},
            **{key: row[key] for key in (*PLACE, *LISTED, *DETAILS, "dining_areas", "experiences", "terms") if key in row},
            **{"url": link(row), "bookable": not listed, "listing_type": "Listing" if listed else "GuestCenter"},
        }

    def opentable_get_menu(self, restaurant_id: str | int, section_name: str | None = None, offset: int | None = None, limit: int | None = None, menu_name: str | None = None) -> dict[str, Any]:
        row = self.restaurant(restaurant_id)
        menus = row.get("menus", [])
        chosen = [menu for menu in menus if menu_name is None or menu["title"].strip().casefold() == menu_name.strip().casefold()]
        status = ("available" if chosen else "menu_not_found") if menus else "external_only" if "menu_url" in row else "not_available"
        result = {
            **{"restaurant_id": row["restaurant_id"], "name": row["name"], "url": link(row), "status": status, "available_menus": [menu["title"] for menu in menus]},
            **{"currency": "USD", "menus": chosen, "menu_url": row.get("menu_url")},
        }
        if section_name is offset is limit is None and len(json.dumps(result, ensure_ascii=False)) <= MENU_CHARACTERS:
            return result
        sections = list(dict.fromkeys(section["title"] for menu in chosen for section in menu["sections"]))
        start, size, at, pages = offset or 0, limit or MENU_ITEMS, 0, []
        for menu in chosen:
            parts = []
            for section in menu["sections"]:
                if section_name is None or section["title"].strip().casefold() == section_name.strip().casefold():
                    items = [item for number, item in enumerate(section["items"], at) if start <= number < start + size]
                    at += len(section["items"])
                    parts += [{**section, "items": items}] if items else []
            pages += [{**menu, "sections": parts}] if parts else []
        found = {} if section_name is None else {"section_found": section_name.strip().casefold() in [title.strip().casefold() for title in sections]}
        paging = {"offset": start, "returned_items": max(0, min(size, at - start)), "total_items": at, "next_offset": start + size if start + size < at else None}
        return {**result, "menus": pages, "available_sections": sections, **found, "pagination": paging}

    # The person.

    def opentable_get_profile(self) -> dict[str, Any]:
        return {"points": 0, **self.state["user"]}

    def opentable_list_favorites(self) -> str:
        rows = [self.restaurants[key] for key in self.state.get("favorites", [])]
        shown = {"neighborhood": "neighborhood", "price_band": "price_range", "rating": "rating", "review_count": "review_count"}
        return json.dumps([{**{key: row[key] for key in ("restaurant_id", "name", "cuisine")}, **{name: row[key] for key, name in shown.items() if key in row}, "url": link(row)} for row in rows], ensure_ascii=False)

    def opentable_add_favorite(self, restaurant_id: int) -> dict[str, Any]:
        self.restaurant(restaurant_id)
        if restaurant_id not in (favorites := self.state.setdefault("favorites", [])):
            favorites.append(restaurant_id)
        return {"favorited": True, "restaurant_id": restaurant_id}

    def opentable_remove_favorite(self, restaurant_id: int) -> dict[str, Any]:
        if restaurant_id not in self.state.get("favorites", []):
            raise ToolError(f"Restaurant {restaurant_id} is not on the Saved Restaurants list")
        self.state["favorites"].remove(restaurant_id)
        return {"removed": True, "restaurant_id": restaurant_id}

    # Reservations.

    def upcoming(self, one: dict[str, Any]) -> bool:
        return one["status"] == "CONFIRMED"

    def told(self, policy: dict[str, Any], day: str, clock: str) -> str:
        """A policy in words, for a reservation at that time."""
        return told(policy, moment(day, clock) - self.now < timedelta(hours=policy["notice_hours"]))

    def shown_reservation(self, one: dict[str, Any]) -> dict[str, Any]:
        restaurant = self.restaurants[one["restaurant_id"]]
        area = next((area["name"] for area in restaurant.get("dining_areas", []) if area["dining_area_id"] == one.get("dining_area_id")), None)
        event = next((row["name"] for row in restaurant.get("experiences", []) if row["experience_id"] == one.get("experience_id")), None)
        return {
            **{"reservation_id": str(one["confirmation_number"]), "confirmation_number": one["confirmation_number"], "restaurant_id": one["restaurant_id"], "restaurant_name": restaurant["name"]},
            **{key: one[key] for key in ("date", "time", "party_size", "status")},
            **{"reservation_type": "Experience" if "experience_id" in one else "Standard", "points": one.get("points", 0), "security_token": one["security_token"]},
            **({"dining_area": area} if area else {}),
            **({"experience": event} if event else {}),
            **({"cancellation_policy": self.told(restaurant["policies"][one["policy"]], one["date"], one["time"])} if "policy" in one else {}),
        }

    def opentable_list_reservations(self, scope: str = "upcoming", start_date: str = "", end_date: str = "") -> str:
        for day in filter(None, (start_date, end_date)):
            self.check_when(day, "00:00", past=True)
        rows = [one for one in self.reservations.values() if scope == "all" or self.upcoming(one) == (scope == "upcoming")]
        rows = [one for one in rows if one["date"] >= start_date and one["date"] <= (end_date or one["date"])]
        ahead, past = ([one for one in sorted(rows, key=lambda one: (one["date"], one["time"])) if self.upcoming(one) == want] for want in (True, False))
        return json.dumps([self.shown_reservation(one) for one in [*ahead, *reversed(past)]], ensure_ascii=False)

    def check_when(self, day: str, clock: str, past: bool = False) -> None:
        if not is_day(day):
            raise ToolError(f"date must be YYYY-MM-DD, a day of the calendar, not {json.dumps(day, ensure_ascii=False)}")
        if problem(CLOCK, clock, "it", {}):
            raise ToolError(f"time must be 24-hour HH:MM (e.g. 19:30), not {json.dumps(clock, ensure_ascii=False)}")
        if not past and moment(day, clock) < self.now:
            raise ToolError(f"{day} has passed: today is {self.today}")

    def free_slots(self, restaurant: dict[str, Any], day: str, clock: str, party_size: int) -> list[dict[str, Any]]:
        asked = moment(day, clock)
        slots = [slot for slot in self.slots[restaurant["restaurant_id"]].values() if slot["tables"] and slot["date"] == day and slot["party"][0] <= party_size <= slot["party"][1]]
        return [
            {
                **{"restaurant_id": restaurant["restaurant_id"], "reservation_token": slot["reservation_token"], "date": day, "time": slot["time"], "party_size": party_size},
                **{"type": "Experience" if "experience_ids" in slot else "Standard", "attributes": [slot["seating"]], "points": slot.get("points", 100), "slot_hash": slot["slot_hash"]},
                **{"booking_type": "experience_mandatory" if "experience_ids" in slot else "instant", "experience_ids": slot.get("experience_ids", [])},
                **({"held_by_reservation": slot["held_by"][0]} if slot["held_by"] else {}),
            }
            for slot in sorted(slots, key=lambda slot: slot["time"]) if -BEFORE <= moment(day, slot["time"]) - asked <= AFTER
        ]

    def bookable(self, restaurant_id: int) -> dict[str, Any]:
        restaurant = self.restaurant(restaurant_id)
        if restaurant.get("listing_only"):
            raise ToolError(f"{restaurant['name']} is only listed on OpenTable, which takes no reservations for it. Contact the restaurant: {restaurant.get('phone') or restaurant.get('website') or link(restaurant)}")
        return restaurant

    def opentable_find_slots(self, restaurant_id: int, date: str, time: str, party_size: int) -> str:
        self.check_when(date, time)
        return json.dumps(self.free_slots(self.bookable(restaurant_id), date, time, party_size), ensure_ascii=False)

    def opentable_find_slots_many(self, restaurant_ids: list[int], date: str, time: str, party_size: int) -> dict[str, Any]:
        self.check_when(date, time)
        asked = list(dict.fromkeys(restaurant_ids))
        answered = [key for key in asked if key in self.restaurants and not self.restaurants[key].get("listing_only")]
        found = [{"restaurant_id": key, "slots": self.free_slots(self.restaurants[key], date, time, party_size)} for key in answered]
        return {"date": date, "time": time, "party_size": party_size, "restaurants": found, "not_returned": [key for key in asked if key not in answered]}

    def chosen_slot(self, restaurant: dict[str, Any], day: str, clock: str, party_size: int, reservation_token: str, slot_hash: str, moved: int | None = None) -> dict[str, Any]:
        """The slot the arguments name, when the person can have it; ``moved`` is the reservation that is changed to it."""
        self.check_when(day, clock)
        slot = self.slots[restaurant["restaurant_id"]].get(slot_hash)
        if slot is None or (slot["reservation_token"], slot["date"], slot["time"]) != (reservation_token, day, clock):
            raise ToolError("OpenTable failed to lock slot: no slot of this restaurant has this slot_hash, reservation_token, date and time. Take all four from one slot of opentable_find_slots.")
        if not slot["party"][0] <= party_size <= slot["party"][1]:
            raise ToolError(f"This slot takes {slot['party'][0]} to {slot['party'][1]} people, not {party_size}. Call opentable_find_slots with the party_size.")
        near = [one for one in self.reservations.values() if self.upcoming(one) and one["confirmation_number"] != moved and abs(moment(one["date"], one["time"]) - moment(day, clock)) < APART]
        if near:
            lines = [f"  • {one['date']} {one['time']} at {self.restaurants[one['restaurant_id']]['name']} (confirmation {one['confirmation_number']} party {one['party_size']})" for one in near]
            raise ToolError("\n".join(["OpenTable won't let you book within 2.5 hours of another reservation of yours. You already have:", *lines, "Choose another time, or ask the user whether to change or cancel that one."]))
        if len(slot["held_by"]) >= slot["tables"] and moved not in slot["held_by"]:
            raise ToolError("OpenTable failed to lock slot: it is no longer available. Call opentable_find_slots for a fresh slot.")
        return slot

    def terms_of(self, restaurant: dict[str, Any], slot: dict[str, Any], dining_area_id: int | None, experience_id: int | None) -> dict[str, Any]:
        """What a preview says of a slot and what a booking then has; what is charged at once is refused."""
        policy = restaurant["policies"][slot["policy"]] if "policy" in slot else None
        offered = slot.get("experience_ids", [])
        if offered and experience_id is None:
            names = [f"{row['experience_id']} ({row['name']})" for row in restaurant["experiences"] if row["experience_id"] in offered]
            raise ToolError(f"This slot requires picking an Experience. Options: {', '.join(names)}. Call again with experience_id set to one of them.")
        if experience_id is not None and experience_id not in offered:
            raise ToolError(f"Experience {experience_id} is not offered on this slot's booking page. Pick an experience_id from the slot's experience_ids{'' if offered else ', which has none'}.")
        experience = next((row for row in restaurant.get("experiences", []) if row["experience_id"] == experience_id), None)
        if policy and policy["type"] == "Deposit":
            raise ToolError(f"This slot charges a deposit to your card at booking, which this server can't preview or book. Book it on OpenTable directly: {link(restaurant)} Restaurant policy: {self.told(policy, slot['date'], slot['time'])}")
        if experience and experience["price_per_cover"]:
            raise ToolError(f"The \"{experience['name']}\" experience is prepaid (${experience['price_per_cover']:g} per person, charged at booking), which this server can't preview or book. Book it on OpenTable directly: {link(restaurant)}")
        if dining_area_id is not None and dining_area_id not in slot["rooms"]:
            raise ToolError(f"Dining area {dining_area_id} is not one of this slot's, {slot['rooms']}")
        valid = [card for card in self.state.get("cards", []) if (card["expiry_year"], card["expiry_month"]) >= (self.today.year, self.today.month)]
        card = next((card for card in valid if card.get("is_default")), valid[0] if valid else None)
        if policy and card is None:
            raise ToolError(f"No default payment method on your OpenTable account that can hold this reservation (expired or inactive saved cards are skipped). Add or update one at {SITE}/account/payment-methods and try again.")
        return {"policy": policy, "experience": experience, "area": dining_area_id or slot["rooms"][0], "card": card if policy else None}

    def preview(self, name: str, restaurant: dict[str, Any], slot: dict[str, Any], party_size: int, said: dict[str, Any], moved: dict[str, Any] | None = None) -> dict[str, Any]:
        policy, card, experience = said["policy"], said["card"], said["experience"]
        hours, words = policy["notice_hours"] if policy else None, self.told(policy, slot["date"], slot["time"]) if policy else "No cancellation policy — book freely."
        return {
            name: self.token(name, slot, party_size, said["area"], experience["experience_id"] if experience else None, moved),
            **{"booking_type": "experience_mandatory" if experience else "instant", "restaurant_name": restaurant["name"], "experience": experience},
            **({"existing_reservation": {key: moved[key] for key in ("confirmation_number", "restaurant_id", "date", "time", "party_size", "dining_area_id") if key in moved}} if moved else {}),
            "reservation": {"date": slot["date"], "time": slot["time"], "party_size": party_size, "restaurant_id": restaurant["restaurant_id"], "dining_area_id": said["area"]},
            "cancellation_policy": {
                **{"type": "no_show_fee" if policy else "none", "amount_usd": policy["amount_usd"] if policy else None, "per_person": bool(policy and policy["per_person"])},
                **{"free_cancel_days": hours // 24 if hours is not None and hours % 24 == 0 else None, "description": words},
            },
            "payment_method": {key: card[key] for key in ("brand", "last4")} if card else None,
            "charges_at_booking": {"amount_usd": 0, "description": f"Nothing charged now — {card['brand']} •••• {card['last4']} held only. {words}" if card else "Nothing charged now — no card required."},
            **{"cc_required": policy is not None, "policy_type": "hold" if policy else "none", "terms": restaurant.get("terms")},
        }

    def token(self, name: str, slot: dict[str, Any], party_size: int, area: int, experience: int | None, moved: dict[str, Any] | None) -> str:
        before = [moved[key] for key in ("confirmation_number", "date", "time", "party_size")] if moved else None
        return f"{name}_{mark(name, slot['reservation_token'], party_size, area, experience, before)}"

    def previewed(self, name: str, given: str, slot: dict[str, Any], party_size: int, area: int | None, experience: int | None, moved: dict[str, Any] | None = None) -> tuple[int, int | None]:
        """The dining area and experience of the preview that gave a token."""
        for room in slot["rooms"]:
            for event in slot.get("experience_ids", [None]):
                if given == self.token(name, slot, party_size, room, event, moved) and area in (None, room) and experience in (None, event):
                    return room, event
        raise ToolError(f"{name} was issued for a different reservation, or not at all (some field has changed since the preview: party_size, date or time, slot, dining area, experience_id or the reservation itself). Call the preview again with the current args.")

    def booked(self, one: dict[str, Any], slot: dict[str, Any], party_size: int, said: dict[str, Any]) -> dict[str, Any]:
        """The reservation ``one`` as it is in ``slot``, and the answer that says so."""
        for key in ("policy", "experience_id"):
            one.pop(key, None)
        one |= {"date": slot["date"], "time": slot["time"], "party_size": party_size, "status": "CONFIRMED", "points": slot.get("points", 100), "dining_area_id": said["area"]}
        one |= ({"policy": slot["policy"]} if "policy" in slot else {}) | ({"experience_id": said["experience"]["experience_id"]} if said["experience"] else {})
        shown = {key: one[key] for key in ("restaurant_id", "date", "time", "party_size", "points", "status")}
        return {
            **{"confirmation_number": one["confirmation_number"], "reservation_id": str(one["confirmation_number"]), "security_token": one["security_token"], **shown},
            **{"cc_required": "policy" in slot, "booking_type": "experience_mandatory" if said["experience"] else "instant"},
        }

    def opentable_book_preview(self, restaurant_id: int, date: str, time: str, party_size: int, reservation_token: str, slot_hash: str, dining_area_id: int | None = None, experience_id: int | None = None, experience_ids: list[int] | None = None) -> dict[str, Any]:
        restaurant = self.bookable(restaurant_id)
        slot = self.chosen_slot(restaurant, date, time, party_size, reservation_token, slot_hash)
        return self.preview("booking_token", restaurant, slot, party_size, self.terms_of(restaurant, slot, dining_area_id, experience_id))

    def opentable_book(self, restaurant_id: int, date: str, time: str, party_size: int, reservation_token: str, slot_hash: str, dining_area_id: int | None = None, booking_token: str | None = None, experience_ids: list[int] | None = None, experience_id: int | None = None) -> dict[str, Any]:
        restaurant = self.bookable(restaurant_id)
        slot = self.chosen_slot(restaurant, date, time, party_size, reservation_token, slot_hash)
        if booking_token is not None:
            dining_area_id, experience_id = self.previewed("booking_token", booking_token, slot, party_size, dining_area_id, experience_id)
        elif "experience_ids" in slot:
            raise ToolError("This is an Experience-mandatory slot. Call opentable_book_preview first to review the policy + choose an experience_id, then pass the returned booking_token back to opentable_book.")
        said = self.terms_of(restaurant, slot, dining_area_id, experience_id)
        if said["policy"] and booking_token is None:
            raise ToolError("This slot requires a credit-card guarantee. Call opentable_book_preview first to review the cancellation policy, then pass the returned booking_token back to opentable_book.")
        while (number := 2_000_000 + self.new_number()) in self.reservations:
            pass
        one = {"confirmation_number": number, "security_token": "st_" + mark("reservation", number)[:32], "restaurant_id": restaurant_id}
        answer = self.booked(one, slot, party_size, said)
        self.state.setdefault("reservations", []).append(one)
        return answer

    def own_reservation(self, restaurant_id: int, confirmation_number: int, security_token: str) -> dict[str, Any]:
        """A reservation that can still be changed or cancelled online."""
        one = self.reservations.get(confirmation_number)
        if one is None:
            raise ToolError(f"Reservation {confirmation_number} was not found on your OpenTable dining dashboard. opentable_list_reservations gives the numbers.")
        restaurant = self.restaurants[one["restaurant_id"]]
        if one["restaurant_id"] != restaurant_id:
            raise ToolError(f"Confirmation {confirmation_number} is your reservation at {restaurant['name']} (restaurant {one['restaurant_id']}), not restaurant {restaurant_id}. Re-check opentable_list_reservations and retry with the matching restaurant_id.")
        if one["security_token"] != security_token:
            raise ToolError(f"The security_token is not that of reservation {confirmation_number}. opentable_list_reservations gives it.")
        if not self.upcoming(one):
            raise ToolError(f"Reservation {confirmation_number} on {one['date']} is {one['status']}, and cannot be changed or cancelled")
        if "policy" in one and moment(one["date"], one["time"]) - self.now < timedelta(hours=(policy := restaurant["policies"][one["policy"]])["notice_hours"]):
            raise ToolError(f"It is too late to change or cancel reservation {confirmation_number} online: {told(policy)} The user has to contact the restaurant: {restaurant.get('phone') or link(restaurant)}")
        return one

    def opentable_modify_preview(self, restaurant_id: int, confirmation_number: int, security_token: str, date: str, time: str, party_size: int, reservation_token: str, slot_hash: str, dining_area_id: int | None = None, experience_id: int | None = None, experience_ids: list[int] | None = None) -> dict[str, Any]:
        one = self.own_reservation(restaurant_id, confirmation_number, security_token)
        restaurant = self.bookable(restaurant_id)
        slot = self.chosen_slot(restaurant, date, time, party_size, reservation_token, slot_hash, confirmation_number)
        return self.preview("modify_token", restaurant, slot, party_size, self.terms_of(restaurant, slot, dining_area_id, experience_id), one)

    def opentable_modify(self, restaurant_id: int, confirmation_number: int, security_token: str, date: str, time: str, party_size: int, reservation_token: str, slot_hash: str, dining_area_id: int | None = None, modify_token: str | None = None, experience_id: int | None = None) -> dict[str, Any]:
        if modify_token is None:
            raise ToolError("opentable_modify requires a modify_token from opentable_modify_preview. The new slot's policy and CC re-hold details can differ from the original — preview is mandatory.")
        one = self.own_reservation(restaurant_id, confirmation_number, security_token)
        restaurant = self.bookable(restaurant_id)
        slot = self.chosen_slot(restaurant, date, time, party_size, reservation_token, slot_hash, confirmation_number)
        said = self.terms_of(restaurant, slot, *self.previewed("modify_token", modify_token, slot, party_size, dining_area_id, experience_id, one))
        return {**self.booked(one, slot, party_size, said), "was_modified": True}

    def opentable_cancel(self, restaurant_id: int, confirmation_number: int, security_token: str) -> dict[str, Any]:
        self.own_reservation(restaurant_id, confirmation_number, security_token)["status"] = "CANCELLED"
        return {"cancelled": True, "state": "CANCELLED", "confirmation_number": confirmation_number}
