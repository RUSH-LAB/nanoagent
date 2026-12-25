"""Amap (高德地图), through the tools of its maker's MCP server.

The tools (connector.json, 11 of its 12) are those of the npm package @amap/amap-maps-mcp-server 0.0.8, build/index.js, by
Amap's own open platform (its package.json says ISC, see LICENSE), and answer with its fields, ``provice`` and ``ciytes`` as it
spells them. Left out is ``maps_ip_location``: nobody asks a map where an IP address is. All tools only read.

What Amap does follows its own pages under lbs.amap.com/api/webservice/guide, read on 2026-12-25:

  * api/georegeo: a point is longitude,latitude with 6 decimals at most. A value that is not there is an empty list. In
    reverse geocoding a municipality (北京, 上海, 天津, 重庆) has no ``city``;
  * api-advanced/search: 20 results. With a city its places come first, and others may follow. Around a point the radius is 0
    to 50,000 m, and more is the default, 5,000; when none is given this server asks for 1,000. Without keywords it finds
    food (05), daily services (07) and buildings (12), the nearest first;
  * api/direction: walking up to 100 km, bicycling up to 500 km, one driving route. Transit needs the city of each end, and
    its ``distance`` is the walk from one end to the other. Distances: 100 origins at most; type 0 is the straight line, 1
    driving, 3 walking up to 5 km; ``info`` says what is wrong with one of them;
  * api-advanced/weatherinfo: a forecast is today's and the next three days', by city or adcode;
  * tools/info: the errors' names (INVALID_PARAMS, NO_ROADS_NEARBY, ROUTE_FAIL, OVER_DIRECTION_RANGE).

Where Amap documents nothing, or the server's answer would mislead here, the choice made is this:

  * no route is ever worked out: one the data lacks is refused by name, with the modes there are. Only the straight line is
    computed, on a sphere of 6,371,000 m;
  * a point stands for the nearest place of the data within 100 m; reverse geocoding takes one within 1 km;
  * an address must fit one place: after its province, city and district, with or without 省, 市, 区, the rest must be the
    place's name, its address up to a house number, or both. Of a name only 博物院, 风景区, 景区, 店 and the branch in brackets may
    be left out: 北京大学 is not 北京大学第三医院, nor is a street the POI on it. What fits none or several is refused by name, with
    the nearest ones, for the answer does not tell a place's name. A city or a district is found only when the data has it as
    a place, never as a place in it;
  * ``city`` of maps_geo and ``types`` of maps_text_search count, though the real server drops them without a word. A city is
    given in Chinese, by citycode, by adcode, or by the pinyin the data has for it;
  * a district without a forecast of its own is answered with its city's, under the city's name;
  * a search finds a place by any of its words, those with the most first, in name, alias, type and tag, or in the address
    and the area too, unless one place fits every word. The types have everyday words beside Amap's own (EVERYDAY): 超市 is
    超级市场. No English word is known: a case in English gives its places English names as ``alias``, and a search without
    Chinese that finds nothing is refused for that reason. A place asked for by its whole name comes first, and | stands between several keywords.
    故宫附近的咖啡 (周边, 周围, 旁边, near) looks for 咖啡 within 5,000 m of the place 故宫, and 故宫500米内的咖啡 within 500; one that
    is not one place is refused, and an area gives only places in it. That place itself is left out when it is
    said by its name, and not when by its address. Around a point only those with the most words stay,
    the nearest first. Generic words without a city are searched for as any other, not answered with a list of cities;
  * the city given for transit must be that of its end;
  * a number given where a text is asked for, such as a radius, is taken as that text, for the server only puts it in a URL;
  * an optional argument given as null or an empty text is as if left out;
  * ``info`` of a distance is passed on, which the real server drops; a walk within transit has no ``origin`` and ``destination``;
  * ``opentime2``, the hours, is a field Amap's pages do not name.

The data file: ``places``, and maybe ``routes`` and ``weather``. Every place has ``id``, ``location`` (a text, 116.397029,39.917839), ``province``,
``city`` (for a municipality the same), ``citycode``, ``district`` and ``adcode``. One with ``name`` is a POI: it has ``type`` (as
风景名胜;风景名胜;世界遗产), ``typecode`` (6 digits) and ``address``, and maybe ``alias``, several with | between, ``tag``, ``business_area``, ``rating``,
``cost`` and ``opentime2``, all texts. One with ``street``, and maybe ``number``, is a plain address, such as a home: only geocoding
finds it, and no tool tells its id. No two places are at one point, each must be found by its whole address and name, an adcode
is of one district, and no alias is another place's name.

A route has ``from`` and ``to`` (ids), ``mode`` (driving, walking, bicycling, transit) and ``distance`` in metres. In the first three it has
``duration`` in seconds, maybe ``steps`` {instruction, road, orientation, distance, duration}, which add up to it, and maybe
``both_ways``, true when the way back is as long: then it has no steps. Otherwise the way back is another route, or there is
none and ``one_way`` is true. In transit ``distance`` is the walk from end to end, and
``transits`` are the ways to go, the best first: ``duration``, waiting included, and ``segments``, each of a ``walking`` {distance,
duration, maybe steps}, then maybe either ``buslines``, one or lines that do as well, {name, from, to, distance, duration, maybe
via_stops}, with maybe ``entrance`` and ``exit`` of the metro, or a ``railway`` {name, trip, duration}.

``pinyin``: cities by their pinyin, as {"beijing": "北京市"}; a case with prompts in English needs it.

``weather``: ``city``, ``adcode`` and ``casts``, one for each of the 4 days from the run's date, with the fields of CAST, all texts.
"""

import json
import math
import re
import unicodedata
from datetime import timedelta
from functools import lru_cache

import apps
from apps import App, ToolError, problem

MODES = {"driving": 10**8, "walking": 100_000, "bicycling": 500_000, "transit": 10**8}  # the longest, in metres
NEAR, AROUND, WIDEST_CITY = 100, 1000, 500_000  # metres
MOST_FOUND, MOST_ORIGINS, WALK_MEASURED, WIDEST, WIDE = 20, 100, 5000, 50_000, 5000
WITHOUT_KEYWORDS = ("05", "07", "12")
FASTEST = {"driving": 60, "walking": 4, "bicycling": 20, "transit": 170}  # metres a second; data beyond it is a mistake
# What people call the places of a type of Amap's.
EVERYDAY = {
    "餐饮服务": "美食 餐馆 餐厅 饭店 饭馆 吃饭 小吃", "风景名胜": "景点 景区 旅游", "住宿服务": "酒店 宾馆 旅馆 旅店 住宿",
    "超级市场": "超市", "医药保健销售店": "药店 药房 药局", "影剧院": "影院 电影", "咖啡厅": "咖啡店 咖啡馆",
    "火车站": "高铁站", "地铁站": "地铁", "公交车站": "公交站", "购物服务": "购物 商店", "运动场馆": "健身房 体育馆", "公共厕所": "厕所 卫生间 洗手间",
    "自动提款机": "ATM 取款机", "机场": "飞机场", "高等院校": "大学",
}
# The place something should be near, and maybe how near: 故宫附近的, 故宫500米内的.
BESIDE = r"(?:the\s+)?([A-Za-z][A-Za-z'’ .-]*?|\S*?)\s*(?:附近|周边|周围|旁边)?\s*(?:(?<=附近)|(?<=周边)|(?<=周围)|(?<=旁边)|(?<![0-9.])([0-9]{1,5}(?:\.[0-9]{1,3})?)\s*(米|公里|千米)\s*(?:范围|之|以)?内)的?"
CAST = ("dayweather", "nightweather", "daytemp", "nighttemp", "daywind", "nightwind", "daypower", "nightpower")
TELLS = ("business_area", "alias", "tag", "rating", "cost", "opentime2")
# The same in English: coffee near the Forbidden City, museums within 2 km of it.
BESIDE_EN = r"(.*?)\s*\b(?:near(?:by|\s+to)?|(?:close|next)\s+to|around|within\s+([0-9]{1,5}(?:\.[0-9]{1,3})?)\s*(km|kilomet(?:er|re)s?|mi|miles?|m|met(?:er|re)s?)\s+(?:of|from))\s+(?:the\s+)?(\S.*)"
# What of a POI's name an address may leave out; without SCENIC it is still the whole name: 西湖 is 西湖风景名胜区 before 西湖区.
LEFT, SCENIC = ("", "博物院", "店"), ("风景名胜区", "风景区", "景区")

FILLED = {"type": "string", "pattern": "[^ ]"}
COUNT = {"type": "integer", "minimum": 0, "maximum": 10**8}


def digits(pattern: str) -> dict:
    return {"type": "string", "pattern": f"^{pattern}$"}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def some(item: dict, **limits) -> dict:
    return {"type": "array", "items": item, **limits}


POINT = r"(-?[0-9]{1,3}(?:\.[0-9]{1,6})?)\s*[,，]\s*(-?[0-9]{1,2}(?:\.[0-9]{1,6})?)"
WHERE = {
    "id": FILLED, "location": FILLED, "province": FILLED, "city": {"type": "string"}, "citycode": digits("0[0-9]{2,3}"), "district": FILLED, "adcode": digits("[1-9][0-9]{5}"),
}
POI = shape(WHERE | {"name": FILLED, "type": FILLED, "typecode": digits("[0-9]{6}"), "address": FILLED}, dict.fromkeys(TELLS, FILLED))
STREET = shape(WHERE | {"street": FILLED}, {"number": FILLED})
SPAN = {"distance": COUNT, "duration": COUNT}
STEPS = {"steps": some(shape({"instruction": FILLED, **SPAN}, {"road": FILLED, "orientation": FILLED}), minItems=1)}
WALK = shape(SPAN, STEPS)
LINE = shape({"name": FILLED, "from": FILLED, "to": FILLED, **SPAN}, {"via_stops": some(FILLED)})
SEGMENT = shape({}, {"walking": WALK, "buslines": some(LINE, minItems=1), "entrance": FILLED, "exit": FILLED, "railway": shape({"name": FILLED, "trip": FILLED, "duration": COUNT}, {})})
ENDS = {"from": FILLED, "to": FILLED, "distance": COUNT | {"minimum": 1}}
ROUTE = shape(ENDS | {"mode": {"type": "string", "enum": ["driving", "walking", "bicycling"]}, "duration": COUNT | {"minimum": 1}}, STEPS | {"both_ways": {"type": "boolean"}, "one_way": {"type": "boolean"}})
TRANSIT = shape(ENDS | {"mode": {"const": "transit"}, "transits": some(shape({"duration": COUNT | {"minimum": 1}, "segments": some(SEGMENT, minItems=1)}, {}), minItems=1)}, {"one_way": {"type": "boolean"}})
DATA = shape(
    {"places": some({"type": "object"})},
    {"routes": some({"type": "object"}), "weather": some(shape({"city": FILLED, "adcode": WHERE["adcode"], "casts": some(shape(dict.fromkeys(CAST, FILLED) | dict.fromkeys(("daytemp", "nighttemp"), digits("-?[0-9]{1,2}")), {}), minItems=4, maxItems=4)}, {})), "pinyin": {"type": "object", "additionalProperties": FILLED}},
)


def pretty(value: dict) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False)


def point(text: str) -> tuple[float, float] | None:
    """The longitude and latitude of a text, or None when it is no such point."""
    found = re.fullmatch(POINT, text.strip(), re.ASCII)
    at = (float(found[1]), float(found[2])) if found else (181, 91)
    return at if abs(at[0]) <= 180 and abs(at[1]) <= 90 else None


def apart(one: tuple[float, float], other: tuple[float, float]) -> float:
    """The metres between two points in a straight line."""
    (lng, lat), (to_lng, to_lat) = [map(math.radians, at) for at in (one, other)]
    half = math.sin((to_lat - lat) / 2) ** 2 + math.cos(lat) * math.cos(to_lat) * math.sin((to_lng - lng) / 2) ** 2
    return 2 * 6_371_000 * math.asin(min(1, math.sqrt(half)))


@lru_cache(2**16)
def squash(text: str) -> str:
    """A name or an address as geocoding compares it: without spaces, punctuation, case and the width of its letters."""
    return re.sub(r"[\W_]", "", unicodedata.normalize("NFKC", text).casefold())


def short(area: str) -> str:
    """北京 of 北京市, 海淀 of 海淀区."""
    return re.sub(r"(?<=..)(?:特别行政区|(?:壮族|回族|维吾尔)?自治区|省|市|区|县)$", "", area)


def like(said: str, street: str, names: list[str]) -> bool:
    """Whether a text, squashed, means the POI at ``street`` though it is not all of a name: see LEFT and the docstring."""
    for part in {said, said.removeprefix(street), said.removesuffix(street)}:
        for name in names:
            for form in (squash(name), squash(re.sub(r"[(（][^()（）]*店[)）]\s*$", "", name))):
                if len(part) > 1 and form.startswith(part) and form[len(part):] in LEFT:
                    return True
    # 望京街10号 of 望京街10号院2号楼, not 望京街1.
    return bool(re.search(r"\D\d+\D?$", said)) and street.startswith(said) and not re.match(r"[\d号]", street[len(said):])


def terms(text: str) -> list[str]:
    """The words ``text`` is looked for by; letters or a number written against Chinese are a word of their own."""
    return apps.terms(re.sub(r"(?<=[\u3400-\u9fff])(?=[0-9A-Za-z])|(?<=[0-9A-Za-z])(?=[\u3400-\u9fff])", " ", text))


def score(asked: list[str], *texts: str) -> int:
    return sum(apps.has(term, *texts) for term in asked)


def beside(text: str) -> tuple[str, str, float | None] | None:
    """Of 故宫500米内的咖啡 or coffee within 500 m of 故宫: 故宫, 咖啡 and 500, or None as the last when only 附近 is said."""
    if said := re.search(BESIDE, text):
        return said[1], f"{text[:said.start()]} {text[said.end():]}".strip(), float(said[2]) * (1 if said[3] == "米" else 1000) if said[2] else None
    if said := re.fullmatch(BESIDE_EN, text.strip(), re.IGNORECASE):
        return said[4], said[1], float(said[2]) * (1000 if said[3].lower().startswith("k") else 1609.344 if said[3].lower().startswith("mi") else 1) if said[2] else None
    return None


def kinds(place: dict) -> list[str]:
    """What a POI is, in Amap's words and in everyday ones."""
    return [place["type"], *(word for kind, words in EVERYDAY.items() if kind in place["type"] for word in words.split())]


def steps_of(way: dict, text: type = str) -> list[dict]:
    """The steps, with their numbers as ``text`` makes them: driving and walking answer with texts, bicycling with numbers."""
    return [{"instruction": step["instruction"], "road": step.get("road", []), "distance": text(step["distance"]), "orientation": step.get("orientation", []), "duration": text(step["duration"])} for step in way.get("steps", [])]


class Amap(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.places, self.points = {}, {}
        for place in self.state["places"]:
            if wrong := problem(POI if "name" in place else STREET, place, "a place", {}):
                raise ValueError(f"places {place.get('id')}: {wrong}")
            if place["id"] in self.places or (at := point(place["location"])) is None or at in self.points.values():
                raise ValueError(f"places {place['id']}: its id or point is another's too, or its location is not longitude,latitude")
            self.places[place["id"]], self.points[place["id"]] = place, at
        self.pinyin = self.state.get("pinyin", {})
        if not all(re.fullmatch("[a-z]+", said) for said in self.pinyin) or not set(self.pinyin.values()) <= {place["city"] for place in self.places.values()}:
            raise ValueError("pinyin: must be small letters without spaces, each for the city of a place")
        codes = {(place["province"], place["city"] or place["district"], place["citycode"]) for place in self.places.values()}
        if len({code[:2] for code in codes}) != len(codes):
            raise ValueError("places: one city has two citycodes")
        districts = {(place["adcode"], *self.areas(place)) for place in self.places.values()}
        if len({district[0] for district in districts}) != len(districts) or len({district[1:] for district in districts}) != len(districts):
            raise ValueError("places: one district has two adcodes, or one adcode two districts")
        if len({(place["adcode"][:2], place["province"]) for place in self.places.values()}) != len({place["adcode"][:2] for place in self.places.values()}):
            raise ValueError("places: the adcodes of two provinces begin with the same two digits")
        if len({(place["adcode"][:4], place["province"], place["city"]) for place in self.places.values()}) != len({place["adcode"][:4] for place in self.places.values()}):
            raise ValueError("places: the adcodes of two cities begin with the same four digits")
        first = {}
        for place in self.places.values():
            other = first.setdefault((place["province"], place["city"]), place)
            if apart(self.points[other["id"]], self.points[place["id"]]) > WIDEST_CITY:
                raise ValueError(f"places {place['id']}: is over {WIDEST_CITY} m from {other['id']}, in the same city")
        named = {squash(place["name"]): place["id"] for place in self.places.values() if "name" in place}
        for place in self.places.values():
            if taken := [alias for alias in place.get("alias", "").split("|") if named.get(squash(alias), place["id"]) != place["id"]]:
                raise ValueError(f"places {place['id']}: the alias {taken[0]!r} is another place's name")
            if (found := self.find(self.whole(place), None)) is not place:
                raise ValueError(f"places {place['id']}: is not found by its whole address: {found if isinstance(found, str) else found['id']}")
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
        cities = [city["adcode"] for city in self.state.get("weather", [])]
        if len(set(cities)) != len(cities):
            raise ValueError("weather: two are of one adcode")
        for city in self.state.get("weather", []):
            if not any(self.in_city(place, city["adcode"]) and self.in_city(place, city["city"]) for place in self.places.values()):
                raise ValueError(f"weather: no place is in both {city['city']} and {city['adcode']}")

    def check_route(self, route: dict) -> None:
        where = f"routes: {route.get('mode')} from {route.get('from')} to {route.get('to')}"
        if wrong := problem(TRANSIT if route.get("mode") == "transit" else ROUTE, route, "a route", {}):
            raise ValueError(f"{where}: {wrong}")
        if route["from"] == route["to"] or not {route["from"], route["to"]} <= set(self.places):
            raise ValueError(f"{where}: must be between two of the places")
        if not 0.99 * apart(self.points[route["from"]], self.points[route["to"]]) - 2 * NEAR <= route["distance"] <= MODES[route["mode"]]:
            raise ValueError(f"{where}: {route['distance']} m is shorter than the straight line, or longer than Amap plans for")
        fastest = min([route["duration"]] if "duration" in route else [transit["duration"] for transit in route["transits"]])
        if route["distance"] > FASTEST[route["mode"]] * fastest + NEAR or route["mode"] != "transit" and fastest > 5 * route["distance"] + 3600:
            raise ValueError(f"{where}: {route['distance']} m in {fastest} s is too fast or too slow")
        if "steps" in route and route.get("both_ways"):
            raise ValueError(f"{where}: steps are for one way only")
        segments = [segment for transit in route.get("transits", []) for segment in transit["segments"]]
        for way in (route, *(segment["walking"] for segment in segments if "walking" in segment)):
            if any("steps" in way and abs(way[total] - sum(step[total] for step in way["steps"])) > len(way["steps"]) for total in SPAN):
                raise ValueError(f"{where}: the steps do not add up")
        for segment in segments:
            if not segment or "railway" in segment and "buslines" in segment or ("entrance" in segment or "exit" in segment) and "buslines" not in segment:
                raise ValueError(f"{where}: a segment is a walk, buslines or a railway, not two of these, and only buslines have an entrance and an exit")
        for transit in route.get("transits", []):
            rides = [part["duration"] for segment in transit["segments"] for part in (segment.get("walking"), segment.get("railway"), min(segment.get("buslines", []), key=lambda line: line["duration"], default=None)) if part]
            if sum(rides) > transit["duration"]:
                raise ValueError(f"{where}: the segments take {sum(rides)} s, longer than the whole, {transit['duration']} s")

    # What the tools find places by.

    def areas(self, place: dict) -> list[str]:
        return list(dict.fromkeys(area for area in (place["province"], place["city"], place["district"]) if area))

    def rests(self, place: dict, text: str) -> list[str]:
        """What is left of a text without the place's province, then also its city, then its district; the last may be empty."""
        left = [squash(text).removeprefix("中国")]
        for area in self.areas(place):
            left += [left[-1].removeprefix(form) for form in (squash(area), squash(short(area))) if left[-1].startswith(form)][:1]
        return left

    def whole(self, place: dict) -> str:
        return "".join((*self.areas(place), *((place["address"], place["name"]) if "name" in place else (place["street"], place.get("number", "")))))

    def nearest(self, at: tuple[float, float], reach: float = NEAR) -> dict | None:
        """The nearest place to a point, within ``reach`` metres."""
        near = [(away, place_id) for place_id, there in self.points.items() if (away := apart(at, there)) <= reach]
        return self.places[min(near)[1]] if near else None

    def in_city(self, place: dict, city: str) -> bool:
        """Whether the place is in the city, or the district, a text names in Chinese or by its code."""
        said = self.pinyin.get(re.sub(r"[\s']", "", city.casefold()), city.strip())
        if not re.fullmatch(r"0?[0-9]{2,6}|[\u3400-\u9fff]+", said, re.ASCII):
            raise ToolError(f"INVALID_PARAMS: city {city!r} must be a name in Chinese (北京), a citycode (010), an adcode (110000)" + (f" or pinyin ({', '.join(self.pinyin)})" if self.pinyin else ""))
        if said.isdigit():
            return said == place["citycode"] or len(said) == 6 and place["adcode"].startswith(re.sub("(?:00){1,2}$", "", said))
        return any(short(said) == short(area) for area in self.areas(place))

    def find(self, address: str, city: str | None) -> dict | str:
        """The one place an address or a name means, or why there is none."""
        fits, areas = [], []
        for place in self.places.values():
            if city and not self.in_city(place, city):
                continue
            if "name" in place:
                name, street = squash(place["name"]), squash(place["address"])
                exact = {name, street + name, *(squash(alias) for alias in place.get("alias", "").split("|"))}
                exact |= {name + street, street}
                exact |= {said.removesuffix(kind) for said in exact for kind in SCENIC}
            else:
                exact = {squash(place["street"] + place.get("number", ""))}
            rests = self.rests(place, address)
            areas += [place] * (not rests[-1])
            # 朝阳公园 is itself first, and only then 公园 in 朝阳: exact before a part, and little taken off before more.
            fits += [(rest not in exact, taken, place) for taken, rest in enumerate(rests) if rest and (rest in exact or "name" in place and like(rest, street, [place["name"], *place.get("alias", "").split("|")]))]
        best = min((fit[:2] for fit in fits), default=None)
        found = [place for *how, place in fits if tuple(how) == best]
        if areas and squash(address) and not (best and not best[0]):
            return f"ENGINE_RESPONSE_DATA_ERROR: {address!r} is an area, which this map does not have as a place. Name a place there: {'; '.join(map(self.whole, areas[:5]))}"
        if len(found) == 1:
            return found[0]
        if found:
            return f"INVALID_PARAMS: {address!r} fits several places; give one's whole address: {'; '.join(map(self.whole, found[:5]))}"
        asked = terms(address)
        close = sorted(self.places.values(), key=lambda place: -score(asked, self.whole(place)))[:3]
        hint = "; ".join(self.whole(place) for place in close if score(asked, self.whole(place)))
        return f"ENGINE_RESPONSE_DATA_ERROR: this map has no {address!r}" + (f" in {city}" if city else "") + (f". The nearest to it: {hint}" if hint else ". Give a street with its number, or the name of a place")

    def by_name(self, said: str, place: dict) -> bool:
        """Whether ``said``, which means the place, says its name, and not only its address."""
        rests = self.rests(place, said)
        if "name" not in place:
            return False
        left = [rests[0], rests[-1].replace(squash(place["address"]), "")]
        return any(part and part in squash(name) for part in left for name in (place["name"], *place.get("alias", "").split("|")))

    def search(self, keywords: str) -> list[tuple[float, dict]]:
        """The POIs that have a word of one of the keywords, which have | between them, and how much of it, from 0 to 1."""
        shares = {}
        for asked in filter(None, map(terms, keywords.split("|"))):
            own, found = {}, {}
            for place in self.places.values():
                if "name" in place:
                    texts = [*(place[field] for field in ("name", "alias", "tag") if field in place), *kinds(place)]
                    own[place["id"]], found[place["id"]] = score(asked, *texts), score(asked, *texts, *self.areas(place), place["address"], place.get("business_area", ""))
            # Those found by their address alone are left out when one is all that was asked for.
            full = any(own[place_id] and count == len(asked) for place_id, count in found.items())
            for place_id, count in found.items():
                if count and (own[place_id] or not full):
                    shares[place_id] = max(count / len(asked), shares.get(place_id, 0))
        if not shares and terms(keywords) and not re.search(r"[\u3400-\u9fff]", keywords):
            raise ToolError(f"Search failed: this map has nothing for {keywords!r}. Its names are in Chinese: search in Chinese")
        return [(shares[place_id], place) for place_id, place in self.places.items() if place_id in shares]

    def ends(self, failed: str, **said: str) -> list[dict]:
        """The places the ends of a route stand for."""
        places = []
        for name, text in said.items():
            if (at := point(text)) is None:
                raise ToolError(f"{failed}: INVALID_PARAMS: {name} must be longitude,latitude with at most 6 decimals (116.397029,39.917839), not {text!r}. maps_geo gives the point of an address")
            if (place := self.nearest(at)) is None:
                raise ToolError(f"{failed}: NO_ROADS_NEARBY: this map has no place within {NEAR} m of {name} {text}. maps_geo and maps_search_detail give the points of places")
            places.append(place)
        return places

    def missing(self, start: dict, goal: dict, mode: str) -> str:
        others = [other for other in MODES if (start["id"], goal["id"], other) in self.routes]
        return f"this map has no {mode} route from {self.whole(start)} to {self.whole(goal)}, " + (f"but has {', '.join(others)}" if others else "nor any other")

    def way(self, failed: str, mode: str, origin: str, destination: str, text: type = str) -> dict:
        """A route by one mode, as its tool answers."""
        start, goal = self.ends(failed, origin=origin, destination=destination)
        route = {"distance": 0, "duration": 0} if start is goal else self.routes.get((start["id"], goal["id"], mode))
        if route is None:
            raise ToolError(f"{failed}: ROUTE_FAIL: {self.missing(start, goal, mode)}")
        return {"origin": origin.strip(), "destination": destination.strip(), "paths": [{"distance": text(route["distance"]), "duration": text(route["duration"]), "steps": steps_of(route, text)}]}

    # The tools.

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        arguments = {name: str(value) if isinstance(value, int | float) and not isinstance(value, bool) else value for name, value in arguments.items()}
        return {name: value for name, value in arguments.items() if name in tool["inputSchema"].get("required", []) or value is not None and value != ""}

    def maps_regeocode(self, location: str) -> str:
        if (at := point(location)) is None:
            raise ToolError(f"RGeocoding failed: INVALID_PARAMS: location must be longitude,latitude with at most 6 decimals (116.397029,39.917839), not {location!r}")
        if (place := self.nearest(at, AROUND)) is None:
            raise ToolError(f"RGeocoding failed: ENGINE_RESPONSE_DATA_ERROR: this map has nothing within {AROUND} m of {location}")
        return pretty({"provice": place["province"], "city": place["city"] if place["city"] not in ("", place["province"]) else [], "district": place["district"]})

    def maps_geo(self, address: str, city: str | None = None) -> str:
        if isinstance(place := self.find(address, city), str):
            raise ToolError(f"Geocoding failed: {place}")
        level = "兴趣点" if "name" in place else "门牌号" if "number" in place else "道路"
        fields = {field: place.get(field) or [] for field in ("province", "city", "citycode", "district", "street", "number", "adcode", "location")}
        return pretty({"return": [{"country": "中国", **fields, "level": level}]})

    def maps_weather(self, city: str) -> str:
        known = self.state.get("weather", [])
        said = self.pinyin.get(re.sub(r"[\s']", "", city.casefold()), city.strip())
        found = [one for one in known if said == one["adcode"] or short(said) == short(one["city"])]
        # A district without a forecast of its own has its city's, under the city's name.
        whose = [place for place in self.places.values() if said in (place["adcode"], place["district"])]
        found = found or [one for one in known if any(self.in_city(place, one["adcode"]) for place in whose)]
        if len(found) != 1:
            raise ToolError(f"Get weather failed: INVALID_PARAMS: this map has {'several forecasts' if found else 'no forecast'} for {city!r}; it has {', '.join(f'{one["city"]} ({one["adcode"]})' for one in known) or 'none at all'}")
        days = [self.today + timedelta(ahead) for ahead in range(4)]
        return pretty({"city": found[0]["city"], "forecasts": [{"date": day.isoformat(), "week": str(day.isoweekday())} | {field: cast[field] for field in CAST} for day, cast in zip(days, found[0]["casts"], strict=True)]})

    def maps_search_detail(self, id: str) -> str:
        place = self.places.get(id.strip())
        if place is None or "name" not in place:
            raise ToolError(f"Get poi detail failed: INVALID_PARAMS: there is no POI with the id {id!r}. maps_text_search and maps_around_search give ids")
        shown = {field: place.get(field) or [] for field in ("id", "name", "location", "address", "business_area", "city", "type", "alias")}
        return pretty(shown | {field: place[field] for field in ("rating", "cost", "opentime2") if field in place})

    def maps_bicycling(self, origin: str, destination: str) -> str:
        return pretty({"data": self.way("Direction bicycling failed", "bicycling", origin, destination, int)})

    def maps_direction_walking(self, origin: str, destination: str) -> str:
        return pretty({"route": self.way("Direction Walking failed", "walking", origin, destination)})

    def maps_direction_driving(self, origin: str, destination: str) -> str:
        return pretty({"route": self.way("Direction Driving failed", "driving", origin, destination)})

    def maps_direction_transit_integrated(self, origin: str, destination: str, city: str, cityd: str) -> str:
        failed = "Direction Transit Integrated failed"
        start, goal = self.ends(failed, origin=origin, destination=destination)
        for name, place, said in (("city", start, city), ("cityd", goal, cityd)):
            if not self.in_city(place, said):
                raise ToolError(f"{failed}: INVALID_PARAMS: {name} is {said!r}, but that end is in {place['city'] or place['district']}")
        if start is goal:
            raise ToolError(f"{failed}: ROUTE_FAIL: origin and destination are the same place, {self.whole(start)}")
        if (route := self.routes.get((start["id"], goal["id"], "transit"))) is None:
            raise ToolError(f"{failed}: ROUTE_FAIL: {self.missing(start, goal, 'transit')}")
        transits = []
        for transit in route["transits"]:
            segments = []
            for segment in transit["segments"]:
                walk = segment.get("walking")
                segments.append({
                    "walking": ({total: str(walk[total]) for total in SPAN} if walk else {}) | {"steps": [{field: step[field] for field in ("instruction", "road", "distance")} for step in steps_of(walk or {})]},
                    "bus": {"buslines": [
                        {"name": line["name"], "departure_stop": {"name": line["from"]}, "arrival_stop": {"name": line["to"]}, "distance": str(line["distance"]), "duration": str(line["duration"]),
                         "via_stops": [{"name": stop} for stop in line.get("via_stops", [])]} for line in segment.get("buslines", [])
                    ]},
                    **{door: {"name": segment[door]} if door in segment else {} for door in ("entrance", "exit")},
                    "railway": {field: segment["railway"][field] for field in ("name", "trip")} if "railway" in segment else {},
                })
            walked = sum(segment["walking"]["distance"] for segment in transit["segments"] if "walking" in segment)
            transits.append({"duration": str(transit["duration"]), "walking_distance": str(walked), "segments": segments})
        return pretty({"route": {"origin": origin.strip(), "destination": destination.strip(), "distance": str(route["distance"]), "transits": transits}})

    def maps_distance(self, origins: str, destination: str, type: str = "1") -> str:
        failed, starts = "Direction Distance failed", origins.split("|")
        if type not in ("0", "1", "3"):
            raise ToolError(f"{failed}: INVALID_PARAMS: type must be 0 (straight line), 1 (driving) or 3 (walking), not {type!r}")
        points = {said: point(said) for said in (*starts, destination)}
        if wrong := [said for said, at in points.items() if at is None]:
            raise ToolError(f"{failed}: INVALID_PARAMS: a point must be longitude,latitude with at most 6 decimals (116.397029,39.917839), origins with | between, not {wrong[0]!r}")
        if len(starts) > MOST_ORIGINS:
            raise ToolError(f"{failed}: INVALID_PARAMS: at most {MOST_ORIGINS} origins in one request")
        mode, results = "driving" if type == "1" else "walking", []
        for number, said in enumerate(starts, 1):
            start, goal = (self.nearest(points[text]) for text in (said, destination))
            if type == "0":
                found = {"distance": str(round(apart(points[said], points[destination]))), "duration": "0"}
            elif start is None or goal is None:
                found = {"info": f"NO_ROADS_NEARBY: this map has no place within {NEAR} m of {said if start is None else destination}"}
            elif (route := {"distance": 0, "duration": 0} if start is goal else self.routes.get((start["id"], goal["id"], mode))) is None:
                found = {"info": f"ROUTE_FAIL: {self.missing(start, goal, mode)}"}
            elif type == "3" and route["distance"] > WALK_MEASURED:
                found = {"info": f"OVER_DIRECTION_RANGE: type 3 measures walks up to {WALK_MEASURED} m; use maps_direction_walking"}
            else:
                found = {total: str(route[total]) for total in SPAN}
            results.append({"origin_id": str(number), "dest_id": "1", **found})
        return pretty({"results": results})

    def maps_text_search(self, keywords: str, city: str = "", types: str = "") -> str:
        near, reach, itself, inside, asked = None, math.inf, None, None, {squash(keyword) for keyword in keywords.split("|")}
        named = {place["id"] for place in self.places.values() if "name" in place and not asked.isdisjoint(map(squash, [place["name"], *place.get("alias", "").split("|")]))}
        if not named and (said := beside(keywords)):
            by, rest, metres = said
            if not by or not terms(rest):
                raise ToolError("Text Search failed: INVALID_PARAMS: say what to look for and near what, as in 故宫附近的咖啡厅, or use maps_around_search with the location of a point")
            near = self.find(by, city)
            if isinstance(near, str) and (metres is not None or " is an area, " not in near):
                raise ToolError(f"Text Search failed: {near}")
            if isinstance(near, dict):
                keywords, reach, itself = rest, WIDE if metres is None else metres, near if self.by_name(by, near) else None
            else:
                keywords, near, inside = rest, None, {place["id"] for place in self.places.values() if not self.rests(place, by)[-1]}
        found = [(share, place) for share, place in self.search(keywords) if not types.strip() or any(self.has_type(place, kind) for kind in types.split("|"))]
        away = {place["id"]: apart(self.points[near["id"]], self.points[place["id"]]) if near else 0 for _, place in found}
        found = [(share, place) for share, place in found if away[place["id"]] <= reach and place is not itself and (inside is None or place["id"] in inside)]
        found.sort(key=lambda one: (bool(city.strip()) and not self.in_city(one[1], city), one[1]["id"] not in named, -one[0], away[one[1]["id"]]))
        return pretty({"suggestion": {"keywords": [], "ciytes": []}, "pois": self.listed([place for _, place in found])})

    def maps_around_search(self, location: str, radius: str = "1000", keywords: str = "") -> str:
        if (at := point(location)) is None:
            raise ToolError(f"Around Search failed: INVALID_PARAMS: location must be longitude,latitude with at most 6 decimals (116.397029,39.917839), not {location!r}")
        if not re.fullmatch(r"[0-9]{1,9}", radius.strip()):
            raise ToolError(f"Around Search failed: INVALID_PARAMS: radius must be a whole number of metres from 0 to {WIDEST}, not {radius!r}")
        reach = int(radius) if int(radius) <= WIDEST else WIDE
        keywords = re.sub(r"^\s*(?:附近|周边|周围|旁边)的?", "", keywords)
        found = self.search(keywords) if keywords.strip() else [(1, place) for place in self.places.values() if place.get("typecode", "").startswith(WITHOUT_KEYWORDS)]
        near = sorted((apart(at, self.points[place["id"]]), -count, place["id"]) for count, place in found if apart(at, self.points[place["id"]]) <= reach)
        return pretty({"pois": self.listed([self.places[place_id] for _, count, place_id in near if count == min(one[1] for one in near)])})

    def has_type(self, place: dict, kind: str) -> bool:
        """Whether a POI is of a type given by its code, 050000 for all of 05, or by a word of its name."""
        if re.fullmatch("[0-9]{6}", kind.strip(), re.ASCII):
            return place["typecode"].startswith(re.sub("(?:00){1,2}$", "", kind.strip()))
        return bool(asked := terms(kind)) and score(asked, *kinds(place)) == len(asked)

    def listed(self, places: list[dict]) -> list[dict]:
        return [{field: place[field] for field in ("id", "name", "address", "typecode")} for place in places[:MOST_FOUND]]
