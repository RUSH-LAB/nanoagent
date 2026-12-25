"""Baidu Maps (百度地图), through the tools of its maker's MCP server.

The tools (connector.json, 7 of its 10) are those of src/baidu-map/python in https://github.com/baidu-maps/mcp at aca9b289
(0.2.4, MIT, see LICENSE), and answer, as it does, with the JSON of Baidu's web service. Left out are ``map_road_traffic``, jams of
the moment within any shape, ``map_ip_location``, for nobody asks a map where an IP address is, and ``map_poi_extract``, which is
a model of Baidu's. All tools only read.

What Baidu does follows its own pages under lbsyun.baidu.com, read on 2026-12-25:

  * webapi/guide/webservice-geocoding and -geocoding-abroad: ``precise``, ``confidence``, ``level``; reverse geocoding tells the
    POIs within 1,000 m and, in ``sematic_description``, what the point is near;
  * webapi/guide/webservice-placeapiV3: 10 results, of the region only, for this server sets region_limit. Around a point the
    radius is 1,000 m when none is given and the results are of the point's city; a place asked for by its name is found
    whatever the radius, and ``distance`` tells how far it is;
  * webapi/directionlite: driving, riding, walking and transit, with their fields and the errors 7 and 1001 when there is no route;
  * webapi/routematrix: the pairs go origin by origin; 100 at most for driving, 50 for riding and walking; walks up to 200
    km; a pair without a result has the value 0;
  * webapi/weatherinquiry/weather: ``now`` and the forecasts from today on, by a district's code or a point, which is
    longitude,latitude there and latitude,longitude everywhere else.

Where Baidu documents nothing, or its answer would mislead here, the choice made is this:

  * no route is ever worked out: one the data lacks is refused by name, with the modes there are. In a matrix it has the
    value 0 and no text, and ``message`` says which pairs those are;
  * a point stands for the nearest place of the data within 100 m; reverse geocoding and the weather take one within 1 km. The
    distances in a straight line are on a sphere of 6,371,000 m;
  * an address must fit one place: after its province, city and district, with or without 省, 市, 区, the rest must be the
    place's name, its address up to a house number, or both. Of a name only 博物院, 风景区, 景区, 店 and the branch in brackets may
    be left out: 北京大学 is not 北京大学第三医院, nor is a street the POI on it. What fits none or several is refused by name, with
    the nearest ones, for the answer does not tell a place's name. A city or a district is found only when the data has it as
    a place, never as a place in it;
  * a POI and a numbered address are ``precise`` with a ``confidence`` of 80, a street without a number is not, with 50;
  * a search finds a place by any of its words, those with the most first, in name, alias, tag, label and brand, or in the
    address and the area too, unless one place fits every word. The tags have everyday words beside Baidu's own (EVERYDAY).
    No English word is known: a case in English gives its places English names as ``alias``, and a search without Chinese
    that finds nothing is refused for that reason. 故宫附近的咖啡 (周边, 周围, 旁边, near) looks for 咖啡 around the place 故宫, the nearest first and in its city only, as
    Baidu keeps to a point's city, and 故宫500米内的咖啡 for none farther
    away; one that is not one place is refused, and an area gives only places in it. That
    place itself is left out when it is said by its name, and not when by its address. A plain address is not found by it;
  * several keywords have commas between them, as the tool says, though Baidu wants $. A region is one of the data's, by name in
    Chinese or by Baidu's code, or 全国, and is refused when this map has nothing there;
  * only China is on this map: ``is_china`` must be true, though the tool's description of it says the reverse;
  * a number given as a text, or a text given as a number, is taken as the other, for the server only puts it in a URL;
  * an optional argument given as null or an empty text is as if left out;
  * reverse geocoding has no ``roads`` and no ``business``, and gives a POI's address without telling its street and number.

The data file: ``places``, and maybe ``routes`` and ``weather``. Every place has ``uid``, ``location`` {lat, lng} (bd09ll), ``province``,
``city`` (for a municipality the same), ``area`` (its district) and ``adcode``, and maybe ``citycode``, Baidu's number of the city (131). One
with ``name`` is a POI: it has ``tag`` (as 旅游景点;博物馆) and ``address``, and maybe the fields of TELLS, all texts, ``alias`` with | between
several. One with ``street``, and maybe ``number``, is a plain address, such as a home: only geocoding finds it. No two places are
at one point, each must be found by its whole address and name, an adcode is of one district, and no alias is another place's name.

A route has ``from`` and ``to`` (uids) and ``mode`` (driving, riding, walking, transit). In the first three it has ``distance`` in metres,
``duration`` in seconds, maybe ``toll`` in yuan (driving), ``steps`` {instruction, distance, duration}, which add up to it, and
``both_ways``, true when the way back is as long: then it has no steps. In transit it has ``plans``, the ways to go, the best first:
``distance``, ``duration``, waiting included, ``price`` in yuan and ``steps`` {instructions, distance, duration, type}, where type is 1 train, 2
plane, 3 bus or metro, 5 walk, 6 coach, and all but a walk have a ``vehicle`` {name, start_name, end_name, and maybe stop_num,
start_time, end_time, direction_text}. The way back is another route, or there is none and ``one_way`` is true.

``weather``: for a district its ``adcode``, ``now`` (NOW), ``forecasts`` (CAST), one for each of the 5 to 7 days from the run's date, and maybe
``indexes`` {name, brief, detail} and ``alerts`` {type, level, title, desc}. The district must be of one of the places.
"""

import json
import math
import re
import unicodedata
from datetime import timedelta
from functools import lru_cache

import apps
from apps import App, ToolError, problem

MODES = ("driving", "riding", "walking", "transit")
FASTEST = {"driving": 60, "walking": 4, "riding": 20, "transit": 300}  # metres a second, a plane too; data beyond it is a mistake
MOST_PAIRS = {"driving": 100, "riding": 50, "walking": 50}
NEAR, AROUND, LONGEST_WALK, WIDEST_CITY = 100, 1000, 200_000, 500_000  # metres
MOST_FOUND, MOST_KEYWORDS, MOST_BYTES = 10, 10, 128
WEEK = "一二三四五六日"
WINDS = ("北", "东北", "东", "东南", "南", "西南", "西", "西北")
TELLS = ("town", "telephone", "status", "alias", "shop_hours", "price", "label", "overall_rating", "comment_num", "brand", "indoor_floor", "best_time", "sug_time", "description")
# What Baidu answers beside a place, and what in detail_info; the last three only the details have.
OUTSIDE, INSIDE = ("town", "telephone", "status"), ("shop_hours", "price", "label", "overall_rating", "comment_num", "brand", "indoor_floor")
LEVELS = {"美食": "餐饮", "酒店": "宾馆", "购物": "购物", "教育培训": "教育", "医疗": "医疗", "金融": "金融", "旅游景点": "旅游景点", "休闲娱乐": "休闲娱乐", "生活服务": "生活服务", "政府机构": "政府机构", "房地产": "地产小区"}
# What people call the places of a tag of Baidu's.
EVERYDAY = {
    "美食": "餐饮 餐馆 餐厅 饭店 饭馆 吃饭 小吃", "旅游景点": "景点 景区 风景名胜", "酒店": "宾馆 旅馆 旅店 住宿",
    "超市": "超级市场", "药店": "药房 药局", "电影院": "影院 电影", "咖啡厅": "咖啡店 咖啡馆",
    "火车站": "高铁站", "地铁站": "地铁", "公交车站": "公交站", "购物": "商店", "健身中心": "健身房", "公共厕所": "厕所 卫生间 洗手间",
    "ATM": "取款机 自动提款机", "飞机场": "机场",
}
# The place something should be near, and maybe how near: 故宫附近的, 故宫500米内的.
BESIDE = r"(?:the\s+)?([A-Za-z][A-Za-z'’ .-]*?|\S*?)\s*(?:附近|周边|周围|旁边)?\s*(?:(?<=附近)|(?<=周边)|(?<=周围)|(?<=旁边)|(?<![0-9.])([0-9]{1,5}(?:\.[0-9]{1,3})?)\s*(米|公里|千米)\s*(?:范围|之|以)?内)的?"
# The same in English: coffee near the Forbidden City, museums within 2 km of it.
BESIDE_EN = r"(.*?)\s*\b(?:near(?:by|\s+to)?|(?:close|next)\s+to|around|within\s+([0-9]{1,5}(?:\.[0-9]{1,3})?)\s*(km|kilomet(?:er|re)s?|mi|miles?|m|met(?:er|re)s?)\s+(?:of|from))\s+(?:the\s+)?(\S.*)"
# What of a POI's name an address may leave out; without SCENIC it is still the whole name: 西湖 is 西湖风景名胜区 before 西湖区.
LEFT, SCENIC = ("", "博物院", "店"), ("风景名胜区", "风景区", "景区")

FILLED = {"type": "string", "pattern": "[^ ]"}
NUMBER = {"type": "number", "minimum": -100, "maximum": 100_000}
COUNT = {"type": "integer", "minimum": 0, "maximum": 10**8}
LENGTH = COUNT | {"minimum": 1}
FLAG = {"type": "boolean"}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def some(item: dict, **limits) -> dict:
    return {"type": "array", "items": item, **limits}


ADCODE = {"type": "string", "pattern": "^[1-9][0-9]{5}$"}
WHERE = {
    "uid": {"type": "string", "pattern": r"^\S+$"}, "province": FILLED, "city": {"type": "string"}, "area": FILLED, "adcode": ADCODE,
    "location": shape({"lat": {"type": "number", "minimum": 0, "maximum": 60}, "lng": {"type": "number", "minimum": 70, "maximum": 140}}, {}),
}
CODE = {"citycode": {"type": "integer", "minimum": 1, "maximum": 9999}}
POI = shape(WHERE | {"name": FILLED, "tag": FILLED, "address": FILLED}, CODE | dict.fromkeys(TELLS, FILLED))
STREET = shape(WHERE | {"street": FILLED}, CODE | {"number": FILLED})
SPAN = {"distance": COUNT, "duration": COUNT}
ENDS = {"from": FILLED, "to": FILLED}
ROUTE = shape(
    ENDS | {"mode": {"type": "string", "enum": list(MODES[:3])}, "distance": LENGTH, "duration": LENGTH},
    {"toll": COUNT, "steps": some(shape({"instruction": FILLED, **SPAN}, {}), minItems=1), "both_ways": FLAG, "one_way": FLAG},
)
VEHICLE = shape({"name": FILLED, "start_name": FILLED, "end_name": FILLED}, {"stop_num": COUNT, "start_time": FILLED, "end_time": FILLED, "direction_text": FILLED})
RIDE = shape({"instructions": FILLED, **SPAN, "type": {"type": "integer", "enum": [1, 2, 3, 5, 6]}}, {"vehicle": VEHICLE})
PLAN = shape({"distance": LENGTH, "duration": LENGTH, "price": {"type": "number", "minimum": 0, "maximum": 100_000}, "steps": some(RIDE, minItems=1)}, {})
TRANSIT = shape(ENDS | {"mode": {"const": "transit"}, "plans": some(PLAN, minItems=1)}, {"one_way": FLAG})
NOW = shape(
    {"text": FILLED, "temp": NUMBER, "feels_like": NUMBER, "rh": NUMBER, "wind_class": FILLED, "wind_dir": FILLED},
    dict.fromkeys(("prec_1h", "clouds", "vis", "aqi", "pm25", "pm10", "no2", "so2", "o3", "co"), NUMBER),
)
CAST = shape({"text_day": FILLED, "text_night": FILLED, "high": NUMBER, "low": NUMBER, "wc_day": FILLED, "wd_day": FILLED, "wc_night": FILLED, "wd_night": FILLED}, {})
WEATHER = shape(
    {"adcode": ADCODE, "now": NOW, "forecasts": some(CAST, minItems=5, maxItems=7)},
    {"indexes": some(shape(dict.fromkeys(("name", "brief", "detail"), FILLED), {})), "alerts": some(shape(dict.fromkeys(("type", "level", "title", "desc"), FILLED), {}))},
)
DATA = shape({"places": some({"type": "object"})}, {"routes": some({"type": "object"}), "weather": some(WEATHER)})


def answer(value: dict) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def refused(why: str) -> ToolError:
    return ToolError(f"API response error: {why}")


def point(text: str) -> dict | None:
    """The point of latitude,longitude, or None for any other text."""
    found = re.fullmatch(r"\s*([+-]?\d{1,3}(?:\.\d{1,20})?)\s*,\s*([+-]?\d{1,3}(?:\.\d{1,20})?)\s*", text, re.ASCII)
    at = {"lat": float(found[1]), "lng": float(found[2])} if found else {"lat": 91, "lng": 181}
    return at if abs(at["lat"]) <= 90 and abs(at["lng"]) <= 180 else None


def apart(one: dict, other: dict) -> float:
    """The metres between two points in a straight line."""
    lat, to_lat = math.radians(one["lat"]), math.radians(other["lat"])
    half = math.sin((to_lat - lat) / 2) ** 2 + math.cos(lat) * math.cos(to_lat) * math.sin(math.radians(other["lng"] - one["lng"]) / 2) ** 2
    return 2 * 6_371_000 * math.asin(min(1, math.sqrt(half)))


def wind(one: dict, other: dict) -> str:
    """Where ``other`` lies from ``one``: 东北."""
    east = math.radians(other["lng"] - one["lng"]) * math.cos(math.radians(one["lat"]))
    return WINDS[round(math.degrees(math.atan2(east, math.radians(other["lat"] - one["lat"]))) / 45) % 8]


def told(value: int, sizes: tuple[tuple[int, str], ...]) -> dict:
    """A distance or a time of a matrix: 850米, 14.2公里, 40分钟, 2.8小时."""
    size, unit = next((one for one in sizes if value >= one[0]), sizes[-1])
    return {"text": f"{math.floor(value / size * 10 + 0.5) / 10:g}{unit}", "value": value}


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


def names(place: dict) -> list[str]:
    return [place["name"], *place.get("alias", "").split("|")]


def beside(text: str) -> tuple[str, str, float | None] | None:
    """Of 故宫500米内的咖啡 or coffee within 500 m of 故宫: 故宫, 咖啡 and 500, or None as the last when only 附近 is said."""
    if said := re.search(BESIDE, text):
        return said[1], f"{text[:said.start()]} {text[said.end():]}".strip(), float(said[2]) * (1 if said[3] == "米" else 1000) if said[2] else None
    if said := re.fullmatch(BESIDE_EN, text.strip(), re.IGNORECASE):
        return said[4], said[1], float(said[2]) * (1000 if said[3].lower().startswith("k") else 1609.344 if said[3].lower().startswith("mi") else 1) if said[2] else None
    return None


def kinds(place: dict) -> list[str]:
    """What a POI is, in Baidu's words and in everyday ones."""
    return [place["tag"], *(word for kind, words in EVERYDAY.items() if kind in place["tag"] for word in words.split())]


class BaiduMaps(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.places = {}
        for place in self.state["places"]:
            if wrong := problem(POI if "name" in place else STREET, place, "a place", {}):
                raise ValueError(f"places {place.get('uid')}: {wrong}")
            if place["uid"] in self.places or place["location"] in [other["location"] for other in self.places.values()]:
                raise ValueError(f"places {place['uid']}: its uid or its point is another's too")
            self.places[place["uid"]] = place
        districts = {(place["adcode"], *self.areas(place)) for place in self.places.values()}
        if len({district[0] for district in districts}) != len(districts) or len({district[1:] for district in districts}) != len(districts):
            raise ValueError("places: one district has two adcodes, or one adcode two districts")
        cities = {(place["province"], place["city"] or place["area"], place["citycode"]) for place in self.places.values() if "citycode" in place}
        if len({city[2] for city in cities}) != len(cities) or len({city[:2] for city in cities}) != len(cities):
            raise ValueError("places: one city has two citycodes, or one citycode two cities")
        if len({(place["adcode"][:2], place["province"]) for place in self.places.values()}) != len({place["adcode"][:2] for place in self.places.values()}):
            raise ValueError("places: the adcodes of two provinces begin with the same two digits")
        if len({(place["adcode"][:4], place["province"], place["city"]) for place in self.places.values()}) != len({place["adcode"][:4] for place in self.places.values()}):
            raise ValueError("places: the adcodes of two cities begin with the same four digits")
        first = {}
        for place in self.places.values():
            other = first.setdefault((place["province"], place["city"]), place)
            if apart(other["location"], place["location"]) > WIDEST_CITY:
                raise ValueError(f"places {place['uid']}: is over {WIDEST_CITY} m from {other['uid']}, in the same city")
        named = {squash(place["name"]): place["uid"] for place in self.places.values() if "name" in place}
        for place in self.places.values():
            if taken := [alias for alias in place.get("alias", "").split("|") if named.get(squash(alias), place["uid"]) != place["uid"]]:
                raise ValueError(f"places {place['uid']}: the alias {taken[0]!r} is another place's name")
            if (found := self.find(self.whole(place))) is not place:
                raise ValueError(f"places {place['uid']}: is not found by its whole address: {found if isinstance(found, str) else found['uid']}")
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
        self.weather = {weather["adcode"]: weather for weather in self.state.get("weather", [])}
        if len(self.weather) != len(self.state.get("weather", [])) or not set(self.weather) <= {place["adcode"] for place in self.places.values()}:
            raise ValueError("weather: two are of one adcode, or one is of no place's district")
        for weather in self.weather.values():
            if any(cast["low"] > cast["high"] for cast in weather["forecasts"]):
                raise ValueError(f"weather {weather['adcode']}: a low is above its high")

    def check_route(self, route: dict) -> None:
        where = f"routes: {route.get('mode')} from {route.get('from')} to {route.get('to')}"
        if wrong := problem(TRANSIT if route.get("mode") == "transit" else ROUTE, route, "a route", {}):
            raise ValueError(f"{where}: {wrong}")
        if route["from"] == route["to"] or not {route["from"], route["to"]} <= set(self.places):
            raise ValueError(f"{where}: must be between two of the places")
        if "steps" in route and route.get("both_ways") or "toll" in route and route["mode"] != "driving":
            raise ValueError(f"{where}: steps are for one way only, and a toll for driving")
        straight = apart(self.places[route["from"]]["location"], self.places[route["to"]]["location"])
        for way in route.get("plans", [route]):
            if way["distance"] + 2 * NEAR < 0.99 * straight or way["distance"] > FASTEST[route["mode"]] * way["duration"] + NEAR:
                raise ValueError(f"{where}: {way['distance']} m in {way['duration']} s is shorter than the straight line, or too fast")
            if "plans" not in route and way["duration"] > 5 * way["distance"] + 3600:
                raise ValueError(f"{where}: {way['distance']} m in {way['duration']} s is too slow")
            far, long = (way[total] - sum(step[total] for step in way.get("steps", [way])) for total in SPAN)
            slack = len(way.get("steps", [way]))
            if abs(far) > slack or long < -slack or long > slack and "plans" not in route:
                raise ValueError(f"{where}: the steps do not add up: {far} m and {long} s are left")
            if any((step["type"] == 5) == ("vehicle" in step) for step in way.get("steps", []) if "type" in step):
                raise ValueError(f"{where}: each step but a walk has a vehicle, and a walk has none")

    # What the tools find places by.

    def areas(self, place: dict) -> list[str]:
        return list(dict.fromkeys(area for area in (place["province"], place["city"], place["area"]) if area))

    def rests(self, place: dict, text: str) -> list[str]:
        """What is left of a text without the place's province, then also its city, then its district; the last may be empty."""
        left = [squash(text).removeprefix("中国")]
        for area in self.areas(place):
            left += [left[-1].removeprefix(form) for form in (squash(area), squash(short(area))) if left[-1].startswith(form)][:1]
        return left

    def street(self, place: dict) -> str:
        """The address without its province, city and district, which Baidu's POIs often repeat."""
        return self.rests(place, place["address"])[-1] and re.sub("^" + "".join(f"(?:{re.escape(area)})?" for area in self.areas(place)), "", place["address"]) if "name" in place else place["street"] + place.get("number", "")

    def formatted(self, place: dict) -> str:
        return "".join((*self.areas(place), self.street(place)))

    def whole(self, place: dict) -> str:
        return self.formatted(place) + place.get("name", "")

    def nearest(self, at: dict, reach: float = NEAR) -> dict | None:
        """The nearest place to a point, within ``reach`` metres."""
        near = [(away, uid) for uid, place in self.places.items() if (away := apart(at, place["location"])) <= reach]
        return self.places[min(near)[1]] if near else None

    def find(self, address: str) -> dict | str:
        """The one place an address or a name means, or why there is none."""
        fits, areas = [], []
        for place in self.places.values():
            street = squash(self.street(place))
            exact = {street} if "name" not in place else {street, street + squash(place["name"]), squash(place["name"]) + street, *map(squash, names(place))}
            exact |= {said.removesuffix(kind) for said in exact for kind in SCENIC if "name" in place}
            rests = self.rests(place, address)
            areas += [place] * (not rests[-1])
            # 朝阳公园 is itself first, and only then 公园 in 朝阳: exact before a part, and little taken off before more.
            fits += [(rest not in exact, taken, place) for taken, rest in enumerate(rests) if rest and (rest in exact or "name" in place and like(rest, street, names(place)))]
        best = min((fit[:2] for fit in fits), default=None)
        found = [place for *how, place in fits if tuple(how) == best]
        if not squash(address):
            return "address is empty"
        if areas and not (best and not best[0]):
            return f"{address!r} is an area, which this map does not have as a place. Name a place there: {'; '.join(map(self.whole, areas[:5]))}"
        if len(found) == 1:
            return found[0]
        if found:
            return f"{address!r} fits several places; give one's whole address: {'; '.join(map(self.whole, found[:5]))}"
        asked = terms(address)
        close = sorted(self.places.values(), key=lambda place: -score(asked, self.whole(place)))[:3]
        hint = "; ".join(self.whole(place) for place in close if score(asked, self.whole(place)))
        return f"this map has no {address!r}" + (f". The nearest to it: {hint}" if hint else ". Give a street with its number, or the name of a place")

    def by_name(self, said: str, place: dict) -> bool:
        """Whether ``said``, which means the place, says its name, and not only its address."""
        rests = self.rests(place, said)
        left = [rests[0], rests[-1].replace(squash(self.street(place)), "")]
        return "name" in place and any(part and part in squash(name) for part in left for name in names(place))

    def search(self, keywords: str) -> dict[str, float]:
        """How much of the keywords each POI has, from 0 to 1, for those that have a word of them."""
        asked, own, found = terms(keywords), {}, {}
        for place in self.places.values():
            if "name" in place:
                texts = [*names(place), *kinds(place), *(place[field] for field in ("label", "brand") if field in place)]
                own[place["uid"]], found[place["uid"]] = score(asked, *texts), score(asked, *texts, *self.areas(place), place["address"], place.get("town", ""))
        # Those found by their address alone are left out when one is all that was asked for.
        full = any(own[uid] and count == len(asked) for uid, count in found.items())
        return {uid: count / len(asked) for uid, count in found.items() if count and (own[uid] or not full)}

    def end(self, name: str, said: str) -> tuple[dict, dict]:
        """An end of a route: its point, and the place it stands for."""
        if at := point(said):
            if place := self.nearest(at):
                return at, place
            raise refused(f"无返回结果: this map has no place within {NEAR} m of {name} {said} (latitude,longitude). map_geocode gives the point of an address")
        if isinstance(place := self.find(said), str):
            raise ToolError(f"Geocoding API error: {name}: {place}")
        return place["location"], place

    def way(self, start: dict, goal: dict, mode: str) -> dict | str:
        """The route, or why there is none."""
        if start is goal:
            return {"distance": 0, "duration": 0}
        if route := self.routes.get((start["uid"], goal["uid"], mode)):
            return route
        others = [other for other in MODES if (start["uid"], goal["uid"], other) in self.routes]
        return f"this map has no {mode} route from {self.whole(start)} to {self.whole(goal)}, " + (f"but has {', '.join(others)}" if others else "nor any other")

    def listed(self, place: dict, away: float | None = None) -> dict:
        """A POI as a search answers with it."""
        shown = {field: place[field] for field in ("name", "location", "address", "province", "city", "area", "adcode", *OUTSIDE, "uid") if field in place}
        inside = {"classified_poi_tag": place["tag"]} | ({} if away is None else {"distance": round(away)}) | ({"new_alias": place["alias"]} if "alias" in place else {})
        return shown | {"detail": 1, "detail_info": inside | {field: place[field] for field in INSIDE if field in place}}

    # The tools.

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        known = tool["inputSchema"]["properties"]
        for name, value in arguments.items():
            kind = known.get(name, {}).get("type")
            if kind == "string" and isinstance(value, int | float) and not isinstance(value, bool):
                arguments[name] = str(value)
            elif kind in ("number", "integer") and isinstance(value, str) and re.fullmatch(r"\s*-?[0-9]{1,9}" + (r"(\.[0-9]{1,20})?" if kind == "number" else "") + r"\s*", value):
                arguments[name] = int(value) if kind == "integer" else float(value)
        return {name: value for name, value in arguments.items() if name in tool["inputSchema"]["required"] or value is not None and value != ""}

    def in_china(self, is_china: str) -> None:
        if is_china != "true":
            raise refused(f"input `is_china` must be `true` (which means in China), not {is_china!r}: this map has only places in China")

    def map_geocode(self, address: str, is_china: str = "true") -> str:
        self.in_china(is_china)
        if len(address.encode()) > MOST_BYTES:
            raise refused(f"Parameter Invalid: address has more than {MOST_BYTES} bytes")
        if isinstance(place := self.find(address), str):
            raise refused(place)
        sharp = "name" in place or "number" in place
        level = LEVELS.get(place["tag"].split(";")[0], place["tag"].split(";")[-1]) if "name" in place else "门址" if sharp else "道路"
        return answer({"status": 0, "result": {"location": place["location"], "precise": int(sharp), "confidence": 80 if sharp else 50, "comprehension": 100, "level": level}})

    def map_reverse_geocode(self, latitude: float, longitude: float) -> str:
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            raise refused("Parameter Invalid: latitude is from -90 to 90, longitude from -180 to 180")
        at = {"lat": latitude, "lng": longitude}
        if (place := self.nearest(at, AROUND)) is None:
            raise refused(f"无返回结果: this map has nothing within {AROUND} m of {latitude},{longitude}")
        pois = sorted((apart(at, poi["location"]), uid) for uid, poi in self.places.items() if "name" in poi and apart(at, poi["location"]) <= AROUND)
        near = [(away, self.places[uid]) for away, uid in pois[:MOST_FOUND]]
        component = {"country": "中国", "country_code": 0, "country_code_iso": "CHN", "country_code_iso2": "CN"} | {field: place[source] for field, source in (("province", "province"), ("city", "city"), ("district", "area"), ("adcode", "adcode"))}
        component |= {"town": place.get("town", ""), "street": place.get("street", ""), "street_number": place.get("number", "")}
        described = f"{near[0][1]['name']}{wind(near[0][1]['location'], at)}{round(near[0][0])}米" if near and round(near[0][0]) else near[0][1]["name"] + "内" if near else ""
        return answer({"status": 0, "result": {
            "location": at, "formatted_address": self.formatted(place), "formatted_address_poi": self.whole(place), "sematic_description": described, "addressComponent": component,
            "pois": [{"addr": poi["address"], "distance": str(round(away)), "name": poi["name"], "tag": poi["tag"], "point": {"x": poi["location"]["lng"], "y": poi["location"]["lat"]}, "tel": poi.get("telephone", ""), "uid": poi["uid"]} for away, poi in near],
        } | ({"cityCode": place["citycode"]} if "citycode" in place else {})})

    def map_search_places(self, query: str, tag: str = "", region: str = "全国", location: str = "", radius: int = AROUND, is_china: str = "true") -> str:
        self.in_china(is_china)
        center, anchor, itself, reach, whole = None, None, None, math.inf, any(squash(query) in map(squash, names(place)) for place in self.places.values() if "name" in place)
        if location and (center := point(location)) is None:
            raise refused(f"Parameter Invalid: location must be latitude,longitude (39.915,116.404), not {location!r}")
        if radius <= 0:
            raise refused("Parameter Invalid: radius must be more than 0 metres")
        if center:
            city = min(self.places.values(), key=lambda place: apart(center, place["location"]), default={"province": "", "city": "", "area": ""})
            inside = [place for place in self.places.values() if (place["province"], place["city"] or place["area"]) == (city["province"], city["city"] or city["area"])]
            reach, query = radius, query if whole else re.sub(r"^\s*(?:附近|周边|周围|旁边)的?", "", query)
        else:
            inside = [place for place in self.places.values() if squash(region) in ("全国", "中国") or str(place.get("citycode")) == region.strip() or squash(region) and not self.rests(place, region)[-1]]
            if not inside and self.places:
                raise refused(f"Parameter Invalid: this map has nothing in region {region!r}. A region is a city's or a district's name in Chinese (北京市, 北京市海淀区), Baidu's code of a city, or 全国. It has: {', '.join(dict.fromkeys(place['city'] or place['area'] for place in self.places.values()))}")
        if not whole and (said := beside(query)):
            by, rest, metres = said
            if not by or not terms(rest):
                raise refused("Parameter Invalid: say what to look for and near what, as in 故宫附近的咖啡厅, or give the location of a point")
            if isinstance(anchor := self.find(by), str) and (metres is not None or " is an area, " not in anchor):
                raise refused(anchor)
            if isinstance(anchor, dict):
                itself = anchor if self.by_name(by, anchor) else None
                query, center, reach = rest, anchor["location"], math.inf if metres is None else metres
                if metres is None:
                    inside = [place for place in inside if (place["province"], place["city"]) == (anchor["province"], anchor["city"])]
            else:
                query, inside = rest, [place for place in inside if not self.rests(place, by)[-1]]
        keywords = [keyword for keyword in re.split("[,，$]", query) if terms(keyword)]
        if not keywords or len(keywords) > MOST_KEYWORDS:
            raise refused(f"Parameter Invalid: query must have 1 to {MOST_KEYWORDS} keywords, with commas between them")
        fits = {}
        for keyword in keywords:
            for uid, share in self.search(keyword).items():
                fits[uid] = max(share, fits.get(uid, 0))
        if not fits and not re.search(r"[\u3400-\u9fff]", query):
            raise refused(f"this map has nothing for {query!r}. Its names are in Chinese: search in Chinese")
        precise = {uid for uid, place in self.places.items() if "name" in place and any(squash(keyword) in map(squash, names(place)) for keyword in keywords)}
        tags, found = [terms(kind) for kind in re.split("[,，]", tag) if terms(kind)], []
        for place in inside:
            if (share := fits.get(place["uid"])) and place is not itself and (not tags or any(score(kind, *kinds(place)) == len(kind) for kind in tags)):
                away = apart(center, place["location"]) if center else None
                if away is None or away <= reach or place["uid"] in precise and not anchor:
                    found.append((place["uid"] not in precise, -share, away or 0, len(found), self.listed(place, away)))
        found.sort(key=lambda one: one[:-1])
        kind = "precise" if any(not one[0] for one in found) else "general"
        return answer({"status": 0, "message": "ok", "result_type": "poi_type", "query_type": kind, "results": [place for *_, place in found[:MOST_FOUND]]})

    def map_place_details(self, uid: str, is_china: str = "true") -> str:
        self.in_china(is_china)
        place = self.places.get(uid.strip())
        if place is None or "name" not in place:
            raise refused(f"Parameter Invalid: there is no POI with the uid {uid!r}. map_search_places gives uids")
        shown = self.listed(place)
        shown["detail_info"] |= {"tag": place["tag"]} | {field: place[field] for field in ("best_time", "sug_time", "description") if field in place}
        return answer({"status": 0, "message": "ok", "result": shown})

    def map_directions_matrix(self, origins: str, destinations: str, model: str = "driving") -> str:
        if model not in MOST_PAIRS:
            raise refused(f"参数错误: model must be driving, riding or walking, not {model!r}" + (". For transit use map_directions" if model == "transit" else ""))
        points = []
        for name, said in (("origins", origins), ("destinations", destinations)):
            points.append([point(one) for one in said.split("|")])
            if None in points[-1]:
                raise refused(f"参数错误: {name} must be latitude,longitude, with | between several (40.056878,116.30815|40.063597,116.364973), not {said.split('|')[points[-1].index(None)]!r}. map_geocode gives the point of an address")
        if len(points[0]) * len(points[1]) > MOST_PAIRS[model]:
            raise refused(f"参数错误: at most {MOST_PAIRS[model]} pairs (origins times destinations) for {model} in one request")
        if model == "walking" and any(apart(start, goal) > LONGEST_WALK for start in points[0] for goal in points[1]):
            raise refused("参数错误: walking is measured for ends up to 200 km apart")
        result, missing, places = [], [], [[self.nearest(at) for at in ends] for ends in points]
        for start_at, start in zip(points[0], places[0], strict=True):
            for goal_at, goal in zip(points[1], places[1], strict=True):
                lost = next((at for at, place in ((start_at, start), (goal_at, goal)) if place is None), None)
                route = f"this map has no place within {NEAR} m of {lost['lat']},{lost['lng']}" if lost else self.way(start, goal, model)
                if isinstance(route, str):
                    missing.append(route)
                    result.append({"distance": {"text": "", "value": 0}, "duration": {"text": "", "value": 0}})
                else:
                    result.append({"distance": told(route["distance"], ((1000, "公里"), (1, "米"))), "duration": told(route["duration"], ((3600, "小时"), (60, "分钟")))})
        return answer({"status": 0, "result": result, "message": "成功" + (f". No result, value 0 and no text: {'; '.join(dict.fromkeys(missing))}" if missing else "")})

    def map_directions(self, origin: str, destination: str, model: str = "driving", is_china: str = "true") -> str:
        self.in_china(is_china)
        if model not in MODES:
            raise refused(f"参数无效: model must be one of {', '.join(MODES)}, not {model!r}")
        (start_at, start), (goal_at, goal) = self.end("origin", origin), self.end("destination", destination)
        if isinstance(route := self.way(start, goal, model), str):
            raise refused(f"{'没有公交方案' if model == 'transit' else '无返回结果'}: {route}")
        ways = route.get("plans", [route])
        routes = [{field: way[field] for field in ("distance", "duration", "toll", "price", "steps") if field in way} for way in ways]
        return answer({"status": 0, "message": "ok", "result": {"origin": start_at, "destination": goal_at, "routes": routes}})

    def map_weather(self, location: str = "", district_id: str = "", is_china: str = "true") -> str:
        self.in_china(is_china)
        code = district_id.strip()
        if location:
            lng, _, lat = location.partition(",")
            if (at := point(f"{lat},{lng}")) is None:
                raise refused(f"请求参数不合法: location must be longitude,latitude (116.404,39.915), not {location!r}")
            if (place := self.nearest(at, AROUND)) is None:
                raise refused(f"请求参数不合法: this map has no place within {AROUND} m of {location} (longitude,latitude; the other tools have latitude first)")
            code = place["adcode"]
        if (weather := self.weather.get(code)) is None:
            known = {place["adcode"]: "".join(self.areas(place)) for place in self.places.values() if place["adcode"] in self.weather}
            raise refused(f"请求参数不合法: this map has no weather for the district {code!r}; it has " + (", ".join(f"{name} ({adcode})" for adcode, name in known.items()) or "none at all"))
        place = next(place for place in self.places.values() if place["adcode"] == code)
        days = [self.today + timedelta(ahead) for ahead in range(len(weather["forecasts"]))]
        return answer({"status": 0, "result": {
            "location": {"country": "中国", "province": place["province"], "city": place["city"], "name": short(place["area"]), "id": code},
            "now": weather["now"] | {"uptime": f"{self.today:%Y%m%d}000000"}, "indexes": weather.get("indexes", []), "alerts": weather.get("alerts", []),
            "forecasts": [cast | {"date": day.isoformat(), "week": f"星期{WEEK[day.weekday()]}"} for day, cast in zip(days, weather["forecasts"], strict=True)],
        }, "message": "success"})
