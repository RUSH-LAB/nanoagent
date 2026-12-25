"""Google Maps, through the tools of the Model Context Protocol project's Google Maps server.

The tools (connector.json, all 7) are those of src/google-maps/index.ts in
https://github.com/modelcontextprotocol/servers-archived at 9be4674d (MIT, see LICENSE), and answer with its fields and its
words. Google's own server, Maps Grounding Lite (developers.google.com/maps/ai/grounding-lite/reference/mcp), has no place
details, no reverse geocoding, no distance matrix and no steps of a route. All tools only read.

What Google Maps does follows its own pages under developers.google.com/maps/documentation, read on 2026-12-25:

  * places/web-service/legacy/search-text: results come in the order of relevance, 20 at most. A circle is preferred, and
    does not leave out what is outside; its radius is 50,000 m at most. A place named in the query goes before ``location``;
  * places/web-service/legacy/details: ``open_now`` is of the current time, ``weekday_text`` a line for each day;
  * geocoding/guides-v3/requests-geocoding and requests-reverse-geocoding: geocoding does not take coordinates; the other
    way gives the closest address within a tolerance; ZERO_RESULTS when there is none;
  * directions/get-directions: an end of a route is ``place_id:`` and an id, coordinates, or an address, which is geocoded.
    Coordinates go to the nearest road. Driving is the default, and there is one route unless alternatives are asked for,
    which this server never does. Distances are told in the units of the origin's country;
  * distance-matrix/usage-and-billing: 25 origins, 25 destinations and 100 pairs at most; a pair has a status of its own;
  * elevation/requests-elevation: 512 points at most; no ``resolution`` when it is not known.

Where Google documents nothing, or its answer would mislead here, the choice made is this:

  * no distance or time is ever worked out: a route the data lacks is refused by name, with the modes there are. In a matrix
    that pair is ZERO_RESULTS, and ``error_message``, which the real server does not pass on, says why;
  * an address must fit one place with each of its words, and is refused when it fits none or several, with the nearest
    ones. Part of a place's name is not enough without its street number, but for a word of PLAIN or its city: Tokyo Station
    is not Tokyo Station North Exit. Google may answer with a partial match, which the server does not show to be one. A number said before a street must
    be that street's; a street without one finds the only place on it, though Google gives the street. A city, a country or a
    postcode, or any number alone, is found only when the data has it as a place, never as a place in it;
  * coordinates stand for the nearest place of the data within 100 m, on which reverse geocoding and elevations rest too;
  * a search finds a place by any of its words, those with the most first, in name, aliases and types, or in the address
    too, unless one place fits every word. The types have everyday words beside Google's own (EVERYDAY): a hotel is lodging;
  * "X near Y" (close to, next to, around) looks for X around the place Y, and "X within 2 km of Y" for no X farther away; a Y
    that is not one place is refused, and an area is searched for by its words. Y itself is left out when it is said by its
    name, and not when by its address or coordinates. Around a point those in the circle come
    first, then the nearest; otherwise the order is the data's. No answer tells how far a place is, so a case must not hang
    on ``radius``;
  * ``location``, ``radius`` and ``mode`` given as null, 0 or an empty text are as if left out;
  * from a place to itself it is 0 m; under 0.1 mi distances are in feet, from 100 km or mi without decimals; the US, UK,
    Liberia and Myanmar have miles;
  * "now", midnight, is the place's local time. Hours are the regular ones, without ``periods``.

The data file: ``places``, and maybe ``routes``. A place has ``place_id``, ``name``, ``formatted_address``, ``location`` {lat, lng}, ``types``
(Google's, as museum) and ``address_components``, by type: a text, or [long, short]; ``country`` must be there, [long, short],
and the city and the postcode too when the address has them, for an area is known by these. It
may have ``aliases``, other names it is found by; ``rating``; ``formatted_phone_number``; ``website``; ``elevation`` in metres;
``reviews`` {author_name, rating, text, date}, 5 at most; and ``opening_hours``: for each day from Monday to Sunday a list of texts
as 09:00-17:30, where 18:00-02:00 ends the next day, 24:00 is midnight, 00:00-24:00 the whole day, and no text is closed. No
two places are at the same point, each must be found by its name and address, no alias is another place's name, and the address
names the country, the postcode, the street and the city of its ``address_components``.

A route has ``from`` and ``to`` (place ids), ``mode`` (driving, walking, bicycling, transit), ``distance`` in metres and ``duration`` in
seconds, as Google gives them; maybe ``summary``, and ``steps`` {instructions, distance, duration}, which add up to it, a transit
step also ``travel_mode`` (WALKING or TRANSIT) and with waiting times between them. A route is for one way; the
way back is another route, or the same one with ``both_ways`` true, which has no steps, or there is none and ``one_way`` is true. A case must hold every pair and mode a sensible person would compare.
"""

import json
import math
import re
from datetime import UTC, date, datetime
from itertools import pairwise

import apps
from apps import App, ToolError, problem

MODES = ("driving", "walking", "bicycling", "transit")
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
NEAR = 100  # metres
MOST_FOUND, WIDEST, MOST_ENDS, MOST_PAIRS, MOST_POINTS = 20, 50_000, 25, 100, 512
FASTEST = {"driving": 60, "walking": 4, "bicycling": 20, "transit": 170}  # metres a second; data beyond it is a mistake
MILES = {"US", "GB", "LR", "MM"}
METRES_A_MILE = 1609.344
# The types of an address's parts, the smallest first, with those Google adds to each.
PARTS = {
    "subpremise": [], "premise": [], "street_number": [], "route": [], "neighborhood": ["political"], "sublocality_level_1": ["sublocality", "political"],
    "locality": ["political"], "postal_town": [], "administrative_area_level_3": ["political"], "administrative_area_level_2": ["political"],
    "administrative_area_level_1": ["political"], "country": ["political"], "postal_code": [],
}
STREET = ("subpremise", "premise", "street_number", "route")
# What people call the places of a type of Google's.
EVERYDAY = {
    "lodging": "hotel, motel, inn, hostel, accommodation, place to stay", "cafe": "coffee shop, coffeehouse, café", "coffee_shop": "cafe, coffeehouse", "pharmacy": "drugstore, chemist",
    "drugstore": "pharmacy, chemist", "supermarket": "grocery store, groceries", "grocery_or_supermarket": "groceries", "grocery_store": "supermarket, groceries",
    "restaurant": "food, dining, place to eat",    "bar": "pub", "movie_theater": "cinema", "gas_station": "petrol station, fuel", "subway_station": "metro, underground, tube", "train_station": "railway, rail", "gym": "fitness center",
    "parking": "car park, garage", "store": "shop", "tourist_attraction": "sight, landmark, sightseeing", "university": "college", "laundry": "laundromat", "doctor": "clinic, physician",
}
# Words a name may be said without.
PLAIN = set("the a an of and at coffee cafe restaurant hotel international inc".split())
# What stands between what is looked for and the place it should be near.
AROUND = r"\b(?:near(?:by|\s+to)?|(?:close|next)\s+to|around|within\s+([0-9]{1,6}(?:\.[0-9]{1,6})?)\s*(km|kilomet(?:er|re)s?|mi|miles?|m|met(?:er|re)s?)\s+(?:of|from))\b"
SHORT = {
    "street": "st", "avenue": "ave", "av": "ave", "boulevard": "blvd", "road": "rd", "drive": "dr", "lane": "ln", "place": "pl", "square": "sq", "court": "ct",
    "highway": "hwy", "parkway": "pkwy", "saint": "st", "mount": "mt", "north": "n", "south": "s", "east": "e", "west": "w", "usa": "us",
}

FILLED = {"type": "string", "pattern": "[^ ]"}
COUNT = {"type": "integer", "minimum": 0, "maximum": 10**9}
STARS = {"minimum": 1, "maximum": 5}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def some(item: dict, **limits) -> dict:
    return {"type": "array", "items": item, **limits}


PART = {"anyOf": [FILLED, some(FILLED, minItems=2, maxItems=2)]}
PLACE = shape(
    {
        "place_id": {"type": "string", "pattern": "^[A-Za-z0-9_-]+$"}, "name": FILLED, "formatted_address": FILLED, "types": some({"type": "string", "pattern": "^[a-z0-9_]+$"}, minItems=1),
        "location": shape({"lat": {"type": "number", "minimum": -90, "maximum": 90}, "lng": {"type": "number", "minimum": -180, "maximum": 180}}, {}),
        "address_components": shape({"country": some(FILLED, minItems=2, maxItems=2)}, {part: PART for part in PARTS if part != "country"}),
    },
    {
        "aliases": some(FILLED), "rating": {"type": "number", **STARS}, "formatted_phone_number": FILLED, "website": FILLED, "elevation": {"type": "number", "minimum": -500, "maximum": 9000},
        "reviews": some(shape({"author_name": FILLED, "rating": {"type": "integer", **STARS}, "text": {"type": "string"}, "date": FILLED}, {}), maxItems=5),
        "opening_hours": shape({day: some({"type": "string", "pattern": "^([01][0-9]|2[0-3]):[0-5][0-9]-(([01][0-9]|2[0-3]):[0-5][0-9]|24:00)$"}) for day in DAYS}, {}),
    },
)
STEP = shape({"instructions": FILLED, "distance": COUNT, "duration": COUNT}, {"travel_mode": {"type": "string", "enum": ["WALKING", "TRANSIT"]}})
ROUTE = shape(
    {"from": FILLED, "to": FILLED, "mode": {"type": "string", "enum": list(MODES)}, "distance": COUNT | {"minimum": 1}, "duration": COUNT | {"minimum": 1}},
    {"summary": {"type": "string"}, "steps": some(STEP, minItems=1), "both_ways": {"type": "boolean"}, "one_way": {"type": "boolean"}},
)
DATA = shape({"places": some(PLACE)}, {"routes": some(ROUTE)})


def pretty(value: dict) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False)


def rounded(value: float) -> int:
    return math.floor(value + 0.5)


def distance(metres: int, miles: bool) -> dict:
    """A distance as Google writes it: 33.3 km, 140 km, 850 m; 20.7 mi, 344 ft."""
    small, unit, large = (f"{rounded(metres / 0.3048)} ft", "mi", metres / METRES_A_MILE) if miles else (f"{metres} m", "km", metres / 1000)
    if large < (0.1 if miles else 1):
        return {"text": small, "value": metres}
    tenths = rounded(large * 10)
    return {"text": f"{tenths // 10}.{tenths % 10} {unit}" if tenths < 1000 else f"{rounded(large):,} {unit}", "value": metres}


def duration(seconds: int) -> dict:
    """A time as Google writes it: 27 mins, 6 hours 49 mins, 3 days 16 hours."""
    minutes = max(rounded(seconds / 60), bool(seconds))
    if minutes >= 24 * 60:
        big, small, names = *divmod(rounded(seconds / 3600), 24), ("day", "hour")
    else:
        big, small, names = *divmod(minutes, 60), ("hour", "min")
    parts = [f"{count} {name}{'' if count == 1 else 's'}" for count, name in zip((big, small), names, strict=True) if count]
    return {"text": " ".join(parts) or "0 mins", "value": seconds}


def apart(one: dict, other: dict) -> float:
    """The metres between two points in a straight line. Only which place is nearest rests on it; no answer tells it."""
    lat, to_lat = math.radians(one["lat"]), math.radians(other["lat"])
    half = math.sin((to_lat - lat) / 2) ** 2 + math.cos(lat) * math.cos(to_lat) * math.sin(math.radians(other["lng"] - one["lng"]) / 2) ** 2
    return 2 * 6_371_000 * math.asin(min(1, math.sqrt(half)))


def point(latitude: float, longitude: float) -> dict | None:
    """The point, or None when there is no such one on the earth."""
    return {"lat": latitude, "lng": longitude} if -90 <= latitude <= 90 and -180 <= longitude <= 180 else None


def coordinates(text: str) -> tuple[float, float] | None:
    """The numbers of 41.43206,-81.38992, or None for any other text."""
    found = re.fullmatch(r"\s*([+-]?[0-9]{1,3}(?:\.[0-9]+)?)\s*,\s*([+-]?[0-9]{1,3}(?:\.[0-9]+)?)\s*", text)
    return (float(found[1]), float(found[2])) if found else None


def plain(text: str) -> str:
    """The text with the words of addresses in their short forms: Main Street is Main St."""
    return re.sub(r"[^\W\d_]+", lambda word: SHORT.get(word[0].casefold(), word[0]), text)


def terms(text: str) -> list[str]:
    """The words ``text`` is looked for by, without the small ones."""
    found = apps.terms(plain(text))
    return [term for term in found if term.casefold() not in apps.SMALL] or found


def number(word: str) -> bool:
    return bool(re.fullmatch(r"\d+[a-z]?", word))


def named(place: dict) -> list[str]:
    return [place["name"], *place.get("aliases", [])]


def label(place: dict) -> str:
    return f"{place['name']} ({place['formatted_address']}, place_id:{place['place_id']})"


def clock(time: str) -> str:
    hour, minute = map(int, time.split(":"))
    return f"{(hour - 1) % 12 + 1}:{minute:02} {'AM' if hour % 24 < 12 else 'PM'}"


def day_text(day: str, spans: list[str]) -> str:
    if spans == ["00:00-24:00"]:
        return f"{day}: Open 24 hours"
    return f"{day}: {', '.join(' – '.join(map(clock, span.split('-'))) for span in spans) or 'Closed'}"


class GoogleMaps(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.places = {place["place_id"]: place for place in self.state["places"]}
        if len(self.places) != len(self.state["places"]):
            raise ValueError("places: two have the same place_id")
        if len({(place["location"]["lat"], place["location"]["lng"]) for place in self.places.values()}) != len(self.places):
            raise ValueError("places: two are at the same point")
        self.regions = {place_id: self.region(place) for place_id, place in self.places.items()}
        for place in self.places.values():
            self.check_place(place)
        self.routes = {}
        for route in self.state.get("routes", []):
            self.check_route(route)
            for ends in [(route["from"], route["to"]), (route["to"], route["from"])][:1 + route.get("both_ways", False)]:
                if (*ends, route["mode"]) in self.routes:
                    raise ValueError(f"routes: two for {route['mode']} from {ends[0]} to {ends[1]}")
                self.routes[*ends, route["mode"]] = route
        for (start, goal, mode), route in self.routes.items():
            if ((goal, start, mode) in self.routes) == route.get("one_way", False):
                raise ValueError(f"routes: {mode} from {start} to {goal}: the way back must be there too, unless one_way is true: then it must not")

    def check_place(self, place: dict) -> None:
        where = f"places {place['place_id']}"
        for review in place.get("reviews", []):
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", review["date"], re.ASCII) or date.fromisoformat(review["date"]) > self.today:
                raise ValueError(f"{where}: a review's date is not a day (2026-01-05) up to the run's date: {review['date']}")
        for day, spans in place.get("opening_hours", {}).items():
            times = [time for span in spans for time in span.split("-")]
            # Only the last may end the next day.
            if any(late <= early for early, late in pairwise(times[:-1])) or times and (times[-1] == times[-2] or times[-1] == "00:00"):
                raise ValueError(f"{where}: opening_hours: {day}: not in order, or one ends at 00:00, which is 24:00: {spans}")
        for day, after in pairwise((*DAYS, DAYS[0])) if "opening_hours" in place else ():
            last, first = place["opening_hours"][day][-1:], place["opening_hours"][after][:1]
            if last and first and last[0][6:] < last[0][:5] and first[0][:5] < last[0][6:]:
                raise ValueError(f"{where}: opening_hours: {day}'s {last[0]} ends after {after}'s {first[0]} begins")
        parts, address = place["address_components"], plain(place["formatted_address"])
        (country, short), cities = parts["country"], [part for part in ("sublocality_level_1", "locality", "postal_town") if part in parts]
        if not re.fullmatch("[A-Z]{2}", short) or not apps.has(f'"{country}"', address) and not apps.has({"US": "us", "GB": "uk"}.get(short, f'"{country}"'), address):
            raise ValueError(f"{where}: country must be [name, two capital letters], and formatted_address name it: {parts['country']}")
        said = {part: any(apps.has(f'"{plain(text)}"', address) for text in ([parts[part]] if isinstance(parts[part], str) else parts[part])) for part in parts}
        missing = [part for part in ("street_number", "route", "postal_code") if not said.get(part, True)]
        if missing := missing or (cities if not any(said[city] for city in cities) else []):
            raise ValueError(f"{where}: formatted_address does not have the {' or '.join(missing)} of address_components")
        if taken := [alias for alias in place.get("aliases", []) for other in self.places.values() if other is not place and apps.words(alias) == apps.words(other["name"])]:
            raise ValueError(f"{where}: the alias {taken[0]!r} is another place's name")
        if (found := self.find(f"{place['name']}, {place['formatted_address']}")) is not place:
            raise ValueError(f"{where}: is not found by its name and address: {found if isinstance(found, str) else label(found)}")

    def check_route(self, route: dict) -> None:
        where = f"routes: {route['mode']} from {route['from']} to {route['to']}"
        if route["from"] == route["to"] or not {route["from"], route["to"]} <= set(self.places):
            raise ValueError(f"{where}: must be between two of the places")
        if route["distance"] + 2 * NEAR < 0.99 * apart(self.places[route["from"]]["location"], self.places[route["to"]]["location"]):
            raise ValueError(f"{where}: {route['distance']} m is shorter than the straight line")
        if route["distance"] > FASTEST[route["mode"]] * route["duration"] + NEAR:
            raise ValueError(f"{where}: {route['distance']} m in {route['duration']} s is too fast")
        if "steps" not in route:
            return
        steps, transit = route["steps"], route["mode"] == "transit"
        far, long = (route[total] - sum(step[total] for step in steps) for total in ("distance", "duration"))
        if route.get("both_ways") or any(("travel_mode" in step) != transit for step in steps):
            raise ValueError(f"{where}: steps are for one way only, and have a travel_mode in transit and in no other mode")
        if abs(far) > len(steps) or long < -len(steps) or long > len(steps) and not transit:
            raise ValueError(f"{where}: the steps do not add up: {far} m and {long} s are left")

    # What the tools find places by.

    def texts(self, place: dict) -> list[str]:
        parts = [text for part in place["address_components"].values() for text in ([part] if isinstance(part, str) else part)]
        return [plain(text) for text in (*named(place), place["formatted_address"], *parts)]

    def region(self, place: dict) -> list[str]:
        """The parts of a place's address that say only what area it is in: its city, its country, its postcode."""
        areas = [plain(text) for part, said in place["address_components"].items() if part not in STREET for text in ([said] if isinstance(said, str) else said)]
        rest = [apps.words(piece) for piece in plain(place["formatted_address"]).split(",")[1:]]
        return areas + [" ".join(piece) for piece in rest if any(all(bool(re.search(r"\d", word)) != digits or apps.has(word, *areas) for word in piece) for digits in (True, False))]

    def numbered(self, said: str, place: dict) -> bool:
        """Whether each number said before a word stands before it in the place's address too: 5 Main St is not 12 Main St, Unit 5."""
        texts, region = [apps.words(text) for text in (*map(plain, named(place)), *plain(place["formatted_address"]).split(","))], self.regions[place["place_id"]]
        for piece in re.split(r",(?!\d)", plain(said)):
            for (one, count), (_, word) in pairwise(pairwise(["", *apps.words(piece)])):
                joined = any((one, count) in pairwise(text) for text in texts)
                if number(count) and not number(word) and word not in apps.SMALL and not joined and not (apps.has(count, *region) and apps.has(word, *region)):
                    before = [([one for one in text[:text.index(word)] if number(one)] or text) for text in texts if word in text]
                    if not any(count in numbers for numbers in before):
                        return False
        return True

    def called(self, said: str, place: dict) -> bool:
        """Whether an address that has only words of the place says enough: a name of it but for PLAIN words, or its address."""
        address = plain(place["formatted_address"])
        if any(number(word) and apps.has(word, address) and not apps.has(word, *self.regions[place["place_id"]]) for word in apps.words(plain(said))) or all(apps.has(term, address) for term in terms(said)):
            return True
        return any(all(set(apps.words(term)) <= PLAIN or apps.has(term, plain(said), *self.regions[place["place_id"]]) for term in apps.terms(plain(name))) for name in named(place))

    def is_area(self, said: str) -> bool:
        return any(all(apps.has(term, *region) for term in terms(said)) for region in self.regions.values())

    def nearest(self, at: dict, field: str = "location") -> dict | None:
        """The nearest place to a point that has ``field``, within NEAR."""
        within = [(away, place_id) for place_id, place in self.places.items() if field in place and (away := apart(at, place["location"])) <= NEAR]
        return self.places[min(within)[1]] if within else None

    def find(self, said: str) -> dict | str:
        """The one place an address or a name means, or why there is none."""
        asked, whole = terms(said), apps.words(plain(said))
        if not whole:
            return "the address is empty"
        if same := [place for place in self.places.values() if label(place) == said.strip()]:
            return same[0]
        exact = [place for place in self.places.values() if whole in [apps.words(plain(text)) for text in (*named(place), place["formatted_address"])]]
        scores = {place_id: sum(apps.has(term, *self.texts(place)) for term in asked) for place_id, place in self.places.items()}
        fits = exact or [self.places[place_id] for place_id, score in scores.items() if score == len(asked) and self.numbered(said, self.places[place_id])]
        # Of Tokyo Station and Tokyo Station North Exit, "Tokyo Station, Tokyo" is the first: it says all of its name.
        said_whole = [place for place in fits if any(terms(name) and all(apps.has(term, plain(said)) for term in terms(name)) for name in named(place))]
        fits = said_whole or [place for place in fits if not all(apps.has(term, *self.regions[place["place_id"]]) for term in asked)] or fits
        if fits and not said_whole and all(apps.has(term, *self.regions[fits[0]["place_id"]]) or all(re.search(r"\d", word) for word in apps.words(term)) for term in asked):
            return f"ZERO_RESULTS: {said!r} is an area or a number alone, which this map does not have as a place. Name a place there: {'; '.join(map(label, fits[:5]))}"
        if len(fits) == 1 and (exact or self.called(said, fits[0])):
            return fits[0]
        if len(fits) == 1:
            return f"ZERO_RESULTS: no place of this map is called {said!r}. The nearest to it: {label(fits[0])}"
        if fits:
            return f"{said!r} fits several places; say one by its name and address: {'; '.join(map(label, fits[:5]))}"
        # One whose whole name was said comes first, however many words of its address were not.
        whole_name = {place_id for place_id, place in self.places.items() if any(terms(name) and all(apps.has(term, plain(said)) for term in terms(name)) for name in named(place))}
        close = [label(self.places[place_id]) for place_id in sorted(scores, key=lambda place_id: (place_id in whole_name, scores[place_id]), reverse=True) if scores[place_id]][:3]
        return f"ZERO_RESULTS: no place of this map fits all of {said!r}. " + (f"The nearest to it: {'; '.join(close)}" if close else "Try maps_search_places with fewer words")

    def by_name(self, said: str, place: dict) -> bool:
        """Whether ``said``, which means the place, says its name or its id, and not only where it is."""
        return not coordinates(said) and (place["place_id"] in said or any(apps.has(term, *map(plain, named(place))) and not apps.has(term, plain(place["formatted_address"])) for term in terms(said)))

    def end(self, said: str) -> dict | str:
        """The place an end of a route means, or why there is none."""
        if (found := re.fullmatch(r"\s*place_id:\s*(\S+)\s*", said)) or said.strip() in self.places:
            place_id = found[1] if found else said.strip()
            return self.places.get(place_id, f"there is no place with the id {place_id}")
        if at := coordinates(said):
            there = point(*at)
            return there and self.nearest(there) or f"no place of this map is within {NEAR} m of {said.strip()} (latitude,longitude). Give an address or place_id:<id>"
        return self.find(said)

    def way(self, start: dict, goal: dict, mode: str) -> dict | str:
        """The route, with its texts, or why there is none."""
        if start is goal:
            route = {"distance": 0, "duration": 0}
        elif (route := self.routes.get((start["place_id"], goal["place_id"], mode))) is None:
            others = [other for other in MODES if (start["place_id"], goal["place_id"], other) in self.routes]
            return f"this map has no {mode} route from {start['name']} to {goal['name']}, " + (f"but has {', '.join(others)}" if others else "nor any other")
        miles = start["address_components"]["country"][1].upper() in MILES
        shown = [{"instructions": step["instructions"], "distance": distance(step["distance"], miles), "duration": duration(step["duration"]),
                  "travel_mode": step.get("travel_mode", mode.upper())} for step in route.get("steps", [])]
        return {"summary": route.get("summary", ""), "distance": distance(route["distance"], miles), "duration": duration(route["duration"]), "steps": shown}

    # The tools.

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        return {name: value for name, value in arguments.items() if name not in ("location", "radius", "mode") or value is not None and value not in ("", 0)}

    def maps_geocode(self, address: str) -> str:
        if coordinates(address):
            raise ToolError("Geocoding failed: INVALID_REQUEST. An address is needed; for coordinates use maps_reverse_geocode")
        if isinstance(found := self.find(address), str):
            raise ToolError(f"Geocoding failed: {found}")
        return pretty({"location": found["location"], "formatted_address": found["formatted_address"], "place_id": found["place_id"]})

    def maps_reverse_geocode(self, latitude: float, longitude: float) -> str:
        if (at := point(latitude, longitude)) is None:
            raise ToolError("Reverse geocoding failed: INVALID_REQUEST. latitude is from -90 to 90, longitude from -180 to 180")
        if (found := self.nearest(at)) is None:
            raise ToolError(f"Reverse geocoding failed: ZERO_RESULTS: no address of this map is within {NEAR} m of {latitude},{longitude}")
        parts = found["address_components"]
        both = {part: [parts[part]] * 2 if isinstance(parts[part], str) else parts[part] for part in PARTS if part in parts}
        components = [{"long_name": long, "short_name": short, "types": [part, *PARTS[part]]} for part, (long, short) in both.items()]
        return pretty({"formatted_address": found["formatted_address"], "place_id": found["place_id"], "address_components": components})

    def maps_search_places(self, query: str, location: dict | None = None, radius: float = WIDEST) -> str:
        center = None
        if location is not None and (center := point(location.get("latitude", 91), location.get("longitude", 181))) is None:
            raise ToolError("Place search failed: INVALID_REQUEST. location needs a latitude from -90 to 90 and a longitude from -180 to 180")
        if not radius > 0:
            raise ToolError("Place search failed: INVALID_REQUEST. radius must be more than 0 metres")
        anchor, itself, strict, said = None, None, False, re.search(AROUND, query, re.IGNORECASE)
        if said and not any(apps.words(name) == apps.words(query) for place in self.places.values() for name in named(place)):
            before, after = query[:said.start()].strip(), query[said.end():].strip()
            here = " ".join(apps.words(after)) in ("", "me", "here", "my location", "this location", "this place")
            if not terms(before):
                raise ToolError("Place search failed: INVALID_REQUEST. Say what to look for before what it is near, as in: museum near <place>")
            if here and center is None and apps.words(after) or here and said[1] and center is None:
                raise ToolError("Place search failed: INVALID_REQUEST. This server does not know where you are; give a location, or the name of a place")
            if not here and (said[1] or not self.is_area(after)):
                if isinstance(anchor := self.end(after), str):
                    raise ToolError(f"Place search failed: {anchor}")
                center, itself = anchor["location"], anchor if self.by_name(after, anchor) else None
            query = before if here or anchor else f"{before} {after}"
            if said[1]:
                strict, radius = True, float(said[1]) * (1000 if said[2].lower().startswith("k") else METRES_A_MILE if said[2].lower().startswith("mi") else 1)
        asked = " ".join(terms(query))
        words = apps.terms(asked)
        found = []
        for place in self.places.values():
            kinds = [*map(plain, named(place)), *(kind.replace("_", " ") for kind in place["types"]), *(word for kind in place["types"] for word in EVERYDAY.get(kind, "").split(", "))]
            away = apart(center, place["location"]) if center else 0
            if place is not itself and not (strict and away > radius) and (score := apps.hits(asked, *kinds, *self.texts(place))):
                found.append((not apps.hits(asked, *kinds), -score, away > min(radius, WIDEST), away, len(found), place))
        if any(not by_address and score == -len(words) for by_address, score, *_ in found):
            found = [one for one in found if not one[0]]
        if not found:
            raise ToolError(f"Place search failed: ZERO_RESULTS: no {'other ' if itself else ''}place of this map{f' within {rounded(radius):,} m' if strict else ''} has a word of {query!r} in its name, type or address")
        found.sort(key=lambda one: one[:-1])
        fields = ("name", "formatted_address", "location", "place_id", "rating", "types")
        return pretty({"places": [{field: place[field] for field in fields if field in place} for *_, place in found[:MOST_FOUND]]})

    def maps_place_details(self, place_id: str) -> str:
        if (place := self.places.get(place_id.strip().removeprefix("place_id:"))) is None:
            raise ToolError(f"Place details request failed: NOT_FOUND: there is no place with the id {place_id!r}. maps_search_places and maps_geocode give ids")
        shown = {field: place[field] for field in ("name", "formatted_address", "location", "formatted_phone_number", "website", "rating") if field in place}
        if "reviews" in place:
            shown["reviews"] = [
                {"author_name": review["author_name"], "rating": review["rating"], "text": review["text"], "time": int(datetime.combine(date.fromisoformat(review["date"]), datetime.min.time(), UTC).timestamp())}
                for review in place["reviews"]
            ]
        if hours := place.get("opening_hours"):
            today, before = hours[DAYS[self.today.weekday()]], hours[DAYS[self.today.weekday() - 1]]
            late = before and before[-1][6:] < before[-1][:5]
            shown["opening_hours"] = {"open_now": bool(late or today and today[0].startswith("00:00")), "weekday_text": [day_text(day, hours[day]) for day in DAYS]}
        return pretty(shown)

    def maps_distance_matrix(self, origins: list[str], destinations: list[str], mode: str = "driving") -> str:
        failed = "Distance matrix request failed:"
        if not origins or not destinations:
            raise ToolError(f"{failed} INVALID_REQUEST. Give at least one origin and one destination")
        if max(len(origins), len(destinations)) > MOST_ENDS:
            raise ToolError(f"{failed} MAX_DIMENSIONS_EXCEEDED. At most {MOST_ENDS} origins and {MOST_ENDS} destinations in one request")
        if len(origins) * len(destinations) > MOST_PAIRS:
            raise ToolError(f"{failed} MAX_ELEMENTS_EXCEEDED. At most {MOST_PAIRS} pairs (origins times destinations) in one request")
        starts, goals = [self.end(said) for said in origins], [self.end(said) for said in destinations]
        rows, missing = [], [found for found in (*starts, *goals) if isinstance(found, str)]
        for start in starts:
            elements = []
            for goal in goals:
                if isinstance(start, str) or isinstance(goal, str):
                    elements.append({"status": "NOT_FOUND"})
                elif isinstance(route := self.way(start, goal, mode), str):
                    missing.append(route)
                    elements.append({"status": "ZERO_RESULTS"})
                else:
                    elements.append({"status": "OK", "duration": route["duration"], "distance": route["distance"]})
            rows.append({"elements": elements})
        addresses = [["" if isinstance(found, str) else found["formatted_address"] for found in ends] for ends in (starts, goals)]
        return pretty({"origin_addresses": addresses[0], "destination_addresses": addresses[1], "results": rows} | ({"error_message": ". ".join(dict.fromkeys(missing))} if missing else {}))

    def maps_elevation(self, locations: list[dict]) -> str:
        points = [point(at["latitude"], at["longitude"]) for at in locations]
        if not 1 <= len(points) <= MOST_POINTS or None in points:
            raise ToolError(f"Elevation request failed: INVALID_REQUEST. Give 1 to {MOST_POINTS} locations, latitude from -90 to 90 and longitude from -180 to 180")
        found = [self.nearest(at, "elevation") for at in points]
        if None in found:
            unknown = points[found.index(None)]
            raise ToolError(f"Elevation request failed: DATA_NOT_AVAILABLE: this map has no elevation within {NEAR} m of {unknown['lat']},{unknown['lng']}")
        return pretty({"results": [{"elevation": place["elevation"], "location": at} for place, at in zip(found, points, strict=True)]})

    def maps_directions(self, origin: str, destination: str, mode: str = "driving") -> str:
        ends = {"origin": self.end(origin), "destination": self.end(destination)}
        if missing := [f"{name}: {found}" for name, found in ends.items() if isinstance(found, str)]:
            raise ToolError(f"Directions request failed: NOT_FOUND: {'. '.join(missing)}")
        if isinstance(route := self.way(*ends.values(), mode), str):
            raise ToolError(f"Directions request failed: ZERO_RESULTS: {route}")
        return pretty({"routes": [route]})
