"""China Railway 12306, through the tools of 12306-mcp: it looks up stations, trains and tickets left, and buys nothing.

The tools (connector.json, all 8) are those of github.com/Joooook/12306-mcp at 8c8469e8 (0.3.11, MIT, see LICENSE), the most used
server for 12306, as its MCP SDK lists them; 12306 has none of its own. Texts, answers and most errors have that server's form.
Its resource with all stations is left out, since a run serves tools only. As there, an error is an ordinary answer, a train
filter of get-interline-tickets looks at the first train only, and a city's name given for a station means all its stations
unless the scope says ``exact``. Changed here: an unknown sortFlag is refused, not passed over.

What 12306 does follows its own pages, read on 2026-12-25:

  * tickets go on sale so many days ahead, today included (``presale_days``): 15, and 30 for trains after 30 December 2026
    (kyfw.12306.cn/otn/leftTicket/init). The data has one number, so no case is dated in the second half of December 2026;
  * a transfer is one change of trains, and only some of those there are get shown (the same page, and
    kyfw.12306.cn/otn/gonggao/chooseSeat_transferConnection.html);
  * no ticket is shown when none is left for the whole way asked for, even if part of the way has some (news.cn, 19 June 2026).

Where these pages settle nothing, the choice made here is this:

  * now is midnight at the start of the run's date in China, whose clock all times have. The last day of the presale period opens
    later that day, at an hour each station sets, so it is not on sale yet;
  * what is left between two stops is the least that is left on any section between them; 20 or more is shown as 有;
  * the price between two stops is the data's own for them, else the sum of its sections. No child, student or other discount;
  * a train that stops at several stations of a city is listed for each pair of them;
  * a transfer has 20 minutes or more in one station, 60 or more between two stations of a city, and 12 hours at most. Two
    trains are shown once, with the transfer in one station and then the longest wait first; not when a seat is left to stay on
    the first train, or to take the second from the start, no earlier than the first, on the same day. Staying on one train with
    two tickets (同车换乘) is shown when no seat is left for the whole way. Without a sortFlag the shortest way comes first;
  * without showWZ a transfer needs a seat, not only standing room, in each train.

The data file: ``presale_days``, ``stations`` and ``trains``.

  * A station is {station_name, station_code, city}, maybe with 12306's other fields (station_id, station_pinyin, station_short,
    station_index, code, r1, r2). The name is without 站, the code has three letters. A city's own code is that of the station
    with its name: without such a station, get-station-code-of-citys does not find the city.
  * A train is {train_no, train_code, train_class_name, stops, seats, runs}, maybe flags (FLAGS) and air_conditioned (true).
    A stop is {station_code}, with arrives but at the first and departs but at the last ("08:05"), and maybe train_code when the
    train has another number from there on (G1202, then G1203). A time earlier than the one before is on the next day.
  * ``seats`` are {seat (SEATS), section_prices}, in yuan, one for each section between two stops, maybe with through_prices
    [{from, to, price}] by station code, for the real price of a way that is not that sum. 无座, standing room, is one of them.
  * A run is {date, left}: the day the train leaves its first stop, and for each seat the tickets left on each section.

A day on which no train of the data runs is refused, not answered with no trains: the data does not cover it.
"""

import json
import re
from collections.abc import Callable
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from typing import Any

from apps import App, ToolError, problem

# 12306's seats: the short name and the letter or digit of each.
SEATS = {
    **{"商务座": ("swz", "9"), "特等座": ("tz", "P"), "一等座": ("zy", "M"), "优选一等座": ("zy", "D"), "二等座": ("ze", "O"), "二等包座": ("ze", "S")},
    **{"高级软卧": ("gr", "6"), "高级动卧": ("gr", "A"), "软卧": ("rw", "4"), "一等卧": ("rw", "I"), "动卧": ("rw", "F"), "硬卧": ("yw", "3"), "二等卧": ("yw", "J")},
    **{"软座": ("rz", "2"), "硬座": ("yz", "1"), "无座": ("wz", "W"), "其他": ("qt", "H")},
}
STANDING = "无座"
FLAGS = ("智能动车组", "复兴号", "静音车厢", "温馨动卧", "动感号", "支持选铺", "老年优惠")
KINDS = {"G": "GC", "D": "D", "Z": "Z", "T": "T", "K": "K"}  # by the letter of a train's number; O is any other
SORTS: dict[str, Callable[[dict[str, Any]], Any]] = {
    "startTime": lambda ticket: (ticket["start_date"], ticket["start_time"]),
    "arriveTime": lambda ticket: (ticket["arrive_date"], ticket["arrive_time"]),
    "duration": lambda ticket: tuple(map(int, ticket["lishi"].split(":"))),
}
PLENTY = 20  # from here on 有
IN_STATION, IN_CITY, LONGEST = timedelta(minutes=20), timedelta(minutes=60), timedelta(hours=12)
ARRIVES = ("当日到达", "次日到达", "第三日到达", "第四日到达", "第五日到达")
NOTHING = "没有查询到相关车次信息"
TEXT = {"type": "string", "pattern": r"^\S+$", "maxLength": 100}
CODE = {"type": "string", "pattern": "^[A-Z]{3}$"}
TRAIN = {"type": "string", "pattern": r"^[A-Z]?[1-9]\d{0,3}$"}
CLOCK = {"type": "string", "pattern": r"^([01]\d|2[0-3]):[0-5]\d$"}
PRICE = {"type": "number", "exclusiveMinimum": 0, "maximum": 100_000}


def of(items: dict[str, Any], least: int = 0) -> dict[str, Any]:
    return {"type": "array", "items": items, "minItems": least}


def shape(required: dict[str, Any], optional: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": required | (optional or {}), "required": list(required), "additionalProperties": False}


STATE = shape({
    "presale_days": {"type": "integer", "minimum": 2, "maximum": 60},
    "stations": of(shape({"station_name": TEXT, "station_code": CODE, "city": TEXT}, dict.fromkeys(("station_id", "station_pinyin", "station_short", "station_index", "code", "r1", "r2"), {"type": "string"}))),
    "trains": of(shape(
        {
            **{"train_no": {"type": "string", "pattern": r"^\w{1,20}$"}, "train_code": TRAIN, "train_class_name": TEXT},
            "stops": of(shape({"station_code": CODE}, {"arrives": CLOCK, "departs": CLOCK, "train_code": TRAIN}), 2),
            "seats": of(shape({"seat": {"enum": list(SEATS)}, "section_prices": of(PRICE)}, {"through_prices": of(shape({"from": CODE, "to": CODE, "price": PRICE}))}), 1),
            "runs": of(shape({"date": {"type": "string", "pattern": r"^20\d\d-\d\d-\d\d$"}, "left": {"type": "object", "additionalProperties": of({"type": "integer", "minimum": 0})}})),
        },
        {"flags": of({"enum": list(FLAGS)}), "air_conditioned": {"type": "boolean"}},
    )),
})


def refuse(text: str) -> ToolError:
    """The server's errors are ordinary answers."""
    return ToolError(text, flagged=False)


def hours(span: timedelta) -> str:
    minutes = int(span.total_seconds()) // 60
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def day_of(value: str) -> date:
    try:
        if re.fullmatch(r"\d{4}-\d\d-\d\d", value, re.ASCII):
            return date.fromisoformat(value)
    except ValueError:
        pass
    raise refuse(f'Error: 日期格式应为 "yyyy-MM-dd"，且须是真实存在的日期，不能是 {value!r}。')


def dumped(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


class Railway12306(App):
    def check_state(self) -> None:
        if found := problem(STATE, self.state, "the data", {}):
            raise ValueError(found)
        self.stations = {station["station_code"]: station for station in self.state["stations"]}
        self.names = {station["station_name"]: station["station_code"] for station in self.state["stations"]}
        self.cities: dict[str, list[str]] = {}
        for station in self.state["stations"]:
            self.cities.setdefault(station["city"], []).append(station["station_code"])
            if station["station_name"].endswith("站") or station["city"].endswith("站"):
                raise ValueError(f"{station['station_name']}: a station's name and city are written without 站")
        if not len(self.stations) == len(self.names) == len(self.state["stations"]) or len({train["train_no"] for train in self.state["trains"]}) != len(self.state["trains"]):
            raise ValueError("two stations have the same name or code, or two trains the same train_no")
        self.days: set[date] = set()  # on which a train of the data is under way
        # The minutes from midnight at each train's start to its arrivals and departures.
        self.clocks = {train["train_no"]: self.clock(train) for train in self.state["trains"]}
        seen: set[tuple[str, str]] = set()
        for train in self.state["trains"]:
            self.check_train(train)
            for run in train["runs"]:
                for code in {train["train_code"], *(stop["train_code"] for stop in train["stops"] if "train_code" in stop)}:
                    if (code, run["date"]) in seen:
                        raise ValueError(f"{code} runs twice on {run['date']}")
                    seen.add((code, run["date"]))
                start = date.fromisoformat(run["date"])
                self.days |= {start + timedelta(days=departs // 1440) for _, departs in self.clocks[train["train_no"]][:-1]}

    def clock(self, train: dict[str, Any]) -> list[tuple[int, int]]:
        found, last, stops = [], 0, train["stops"]
        for at, stop in enumerate(stops):
            if ("arrives" in stop, "departs" in stop) != (at > 0, at < len(stops) - 1):
                raise ValueError(f"{train['train_code']}: each stop has arrives, but not the first, and departs, but not the last")
            both = []
            for key in ("arrives", "departs"):
                if key in stop:
                    minutes = int(stop[key][:2]) * 60 + int(stop[key][3:])
                    last += (minutes - last) % 1440
                    both.append(last)
            found.append((both[0], both[-1]))
        if last // 1440 >= len(ARRIVES) or any(arrives <= before for (_, before), (arrives, _) in zip(found, found[1:], strict=False)):
            raise ValueError(f"{train['train_code']} takes more than {len(ARRIVES)} days, or no time between two stops")
        if any(departs - arrives > 360 for arrives, departs in found):
            raise ValueError(f"{train['train_code']} stands at a station for more than 6 hours: a stop departs before it arrives, or a time is wrong")
        return found

    def check_train(self, train: dict[str, Any]) -> None:
        name, codes, sections = train["train_code"], [stop["station_code"] for stop in train["stops"]], len(train["stops"]) - 1
        if not set(codes) <= set(self.stations) or len(set(codes)) != len(codes):
            raise ValueError(f"{name} stops at a station that is not in the data, or twice at one")
        seats = [seat["seat"] for seat in train["seats"]]
        if len(set(seats)) != len(seats) or len({run["date"] for run in train["runs"]}) != len(train["runs"]):
            raise ValueError(f"{name} has a seat or a run twice")
        for seat in train["seats"]:
            through = [(price["from"], price["to"]) for price in seat.get("through_prices", [])]
            if len(seat["section_prices"]) != sections or len(set(through)) != len(through) or any(not {*ends} <= set(codes) or codes.index(ends[0]) >= codes.index(ends[1]) for ends in through):
                raise ValueError(f"{name}'s {seat['seat']} needs a price for each of its {sections} sections, and through_prices once each, along its way")
        for run in train["runs"]:
            date.fromisoformat(run["date"])
            if set(run["left"]) != set(seats) or any(len(left) != sections for left in run["left"].values()):
                raise ValueError(f"{name}'s run of {run['date']} needs the tickets left of each seat on each of its {sections} sections")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """The real server takes the format in any case, which its schema does not show."""
        return {key: value.lower() if key == "format" and isinstance(value, str) else value for key, value in arguments.items()}

    # What the tools look up

    def matching(self, asked: str, scope: str) -> set[str] | None:
        """The stations a name or code means, or None."""
        name = asked.strip().removesuffix("站")
        code = asked.strip() if asked.strip() in self.stations else self.names.get(name)
        if scope == "city" and name not in self.cities and code:
            name = self.stations[code]["city"]
        if scope != "exact" and name in self.cities:
            return set(self.cities[name])
        return {code} if code else None

    def day_on_sale(self, value: str) -> date:
        day, ahead = day_of(value), self.state["presale_days"]
        if day < self.today:
            raise refuse("Error: The date cannot be earlier than today.")
        if not self.on_sale(day):
            raise refuse(f"12306通常提前{ahead}天（含当天）预售车票，所选日期的车票可能尚未开售，预计于{day - timedelta(days=ahead - 1)}开售，具体起售时间因车站而异。")
        if day not in self.days:
            raise refuse(f"Error: get tickets data failed. 没有{day}的列车数据。")
        return day

    def on_sale(self, day: date) -> bool:
        return (day - self.today).days < self.state["presale_days"] - 1

    def code(self, train: dict[str, Any], at: int) -> str:
        """A train's number at one of its stops."""
        return next((stop["train_code"] for stop in reversed(train["stops"][:at + 1]) if "train_code" in stop), train["train_code"])

    def ticket(self, train: dict[str, Any], run: dict[str, Any], start: int, end: int) -> dict[str, Any]:
        """The tickets of a run between two of its stops."""
        origin, destination = (train["stops"][at]["station_code"] for at in (start, end))
        leaves, lands = self.moment(train, run, start, 1), self.moment(train, run, end, 0)
        prices = []
        for seat in train["seats"]:
            left = min(run["left"][seat["seat"]][start:end])
            price = next((Decimal(str(price["price"])) for price in seat.get("through_prices", []) if (price["from"], price["to"]) == (origin, destination)), None)
            price = float(price or sum(Decimal(str(section)) for section in seat["section_prices"][start:end]))
            short, letter = SEATS[seat["seat"]]
            prices.append({"seat_name": seat["seat"], "short": short, "seat_type_code": letter, "num": "有" if left >= PLENTY else str(left) if left else "无", "price": int(price) if price.is_integer() else price, "discount": None})
        return {
            **{"train_no": train["train_no"], "start_date": leaves.date().isoformat(), "arrive_date": lands.date().isoformat(), "start_train_code": self.code(train, start)},
            **{"start_time": f"{leaves:%H:%M}", "arrive_time": f"{lands:%H:%M}", "lishi": hours(lands - leaves)},
            **{"from_station": self.stations[origin]["station_name"], "to_station": self.stations[destination]["station_name"], "from_station_telecode": origin, "to_station_telecode": destination},
            **{"prices": prices, "dw_flag": [flag for flag in FLAGS if flag in train.get("flags", [])]},
        }

    def moment(self, train: dict[str, Any], run: dict[str, Any], at: int, which: int) -> datetime:
        """When a run arrives at a stop (``which`` 0) or departs from it (1)."""
        return datetime.combine(date.fromisoformat(run["date"]), time()) + timedelta(minutes=self.clocks[train["train_no"]][at][which])

    def boardings(self, stations: set[str], first: datetime, last: datetime) -> list[tuple[dict[str, Any], dict[str, Any], int]]:
        """Each run that departs from one of ``stations`` between two moments, with that stop."""
        return [
            (train, run, at) for train in self.state["trains"] for at, stop in enumerate(train["stops"][:-1]) if stop["station_code"] in stations
            for run in train["runs"] if first <= self.moment(train, run, at, 1) <= last
        ]

    def ends(self, train: dict[str, Any], start: int, stations: set[str]) -> list[int]:
        return [at for at in range(start + 1, len(train["stops"])) if train["stops"][at]["station_code"] in stations]

    def free(self, ticket: dict[str, Any], standing: bool = True) -> bool:
        return any(price["num"] != "无" and (standing or price["seat_name"] != STANDING) for price in ticket["prices"])

    def chosen(self, tickets: list[dict[str, Any]], flags: str, earliest: float, latest: float, sort: str, reverse: bool, limit: float) -> list[dict[str, Any]]:
        """The tickets, or pairs of them, that the filters leave, in the order asked for."""
        def kind(ticket: dict[str, Any]) -> bool:
            letter, dw = ticket["start_train_code"][0], ticket.get("ticketList", [ticket])[0]["dw_flag"]
            other = not any(letter in letters for letters in KINDS.values())
            return any(flag in KINDS and letter in KINDS[flag] or flag == "O" and other or flag == "F" and "复兴号" in dw or flag == "S" and "智能动车组" in dw for flag in flags)

        if sort and sort not in SORTS:
            raise refuse(f"Error: 不支持的 sortFlag {sort!r}，可选：{', '.join(SORTS)}。")
        if isinstance(limit, float) and not limit.is_integer():
            raise refuse("Error: limitedNum 必须是整数。")
        if earliest >= latest:
            raise refuse("Error: earliestStartTime 必须早于 latestStartTime。")
        found = [ticket for ticket in tickets if (not flags or kind(ticket)) and earliest <= int(ticket["start_time"][:2]) + int(ticket["start_time"][3:]) / 60 < latest]
        if sort:
            found.sort(key=SORTS[sort], reverse=reverse)
        return found[:int(limit)] if limit else found

    # What the tools show

    def lines(self, tickets: list[dict[str, Any]]) -> str:
        shown = "车次|出发站 -> 到达站|出发时间 -> 到达时间|历时\n"
        for ticket in tickets:
            shown += f"{ticket['start_train_code']} {self.way(ticket, ' -> ')} {ticket['start_time']} -> {ticket['arrive_time']} 历时：{ticket['lishi']}"
            shown += "".join(f"\n- {price['seat_name']}: {self.left(price)} {price['price']}元" for price in ticket["prices"]) + "\n"
        return shown

    def way(self, ticket: dict[str, Any], between: str) -> str:
        return between.join(f"{ticket[f'{end}_station']}(telecode:{ticket[f'{end}_station_telecode']})" for end in ("from", "to"))

    def left(self, price: dict[str, Any]) -> str:
        return {"有": "有票", "无": "无票"}.get(price["num"], f"剩余{price['num']}张票")

    # The tools

    def get_current_date(self) -> str:
        return self.today.isoformat()

    def named(self, code: str) -> dict[str, str]:
        return {"station_code": code, "station_name": self.stations[code]["station_name"]}

    def get_stations_code_in_city(self, city: str) -> str:
        if city.strip() not in self.cities:
            raise refuse("Error: City not found. ")
        return dumped([self.named(code) for code in self.cities[city.strip()]])

    def get_station_code_of_citys(self, citys: str) -> str:
        found = {city.strip(): self.names.get(city.strip()) for city in citys.split("|")}
        return dumped({city: self.named(code) if code and self.stations[code]["city"] == city else {"error": "未检索到城市。"} for city, code in found.items()})

    def get_station_code_by_names(self, stationNames: str) -> str:  # noqa: N803
        names = [name.strip().removesuffix("站") for name in stationNames.split("|")]
        return dumped({name: self.named(self.names[name]) if name in self.names else {"error": "未检索到车站。"} for name in names})

    def get_station_by_telecode(self, stationTelecode: str) -> str:  # noqa: N803
        if stationTelecode.strip() not in self.stations:
            raise refuse("Error: Station not found. ")
        return dumped(self.stations[stationTelecode.strip()])

    def get_tickets(
        self, date: str, fromStation: str, toStation: str, fromScope: str, toScope: str, trainFilterFlags: str, earliestStartTime: float,  # noqa: N803
        latestStartTime: float, sortFlag: str, sortReverse: bool, limitedNum: float, format: str,  # noqa: N803
    ) -> str:
        day, origins, destinations = self.day_on_sale(date), self.matching(fromStation, fromScope), self.matching(toStation, toScope)
        if not origins or not destinations:
            raise refuse("Error: Departure or arrival station not found.")
        if origins & destinations:
            raise refuse("Error: 出发地与到达地相同。同城两站之间请把 fromScope 和 toScope 设为 exact。")
        start = datetime.combine(day, time())
        tickets = [self.ticket(train, run, at, end) for train, run, at in self.boardings(origins, start, start + timedelta(minutes=1439)) for end in self.ends(train, at, destinations)]
        tickets = self.chosen(tickets, trainFilterFlags, earliestStartTime, latestStartTime, sortFlag, sortReverse, limitedNum)
        if format == "json":
            return dumped(tickets)
        if not tickets:
            return NOTHING
        if format == "text":
            return self.lines(tickets)
        shown = "车次,出发站,到达站,出发时间,到达时间,历时,票价,特色标签\n"
        for ticket in tickets:
            prices = "".join(f"{price['seat_name']}: {self.left(price)}{price['price']}元," for price in ticket["prices"])
            shown += f"{ticket['start_train_code']},{self.way(ticket, ',')},{ticket['start_time']},{ticket['arrive_time']},{ticket['lishi']},[{prices}],{'&'.join(ticket['dw_flag']) or '/'}\n"
        return shown

    def get_interline_tickets(
        self, date: str, fromStation: str, toStation: str, fromScope: str, toScope: str, middleScope: str, middleStation: str, showWZ: bool, trainFilterFlags: str,  # noqa: N803
        earliestStartTime: float, latestStartTime: float, sortFlag: str, sortReverse: bool, limitedNum: float, format: str,  # noqa: N803
    ) -> str:
        day, origins, destinations = self.day_on_sale(date), self.matching(fromStation, fromScope), self.matching(toStation, toScope)
        middle = self.matching(middleStation, middleScope) if middleStation.strip() else set(self.stations)
        if not origins or not destinations or not middle:
            raise refuse("Error: Departure, arrival or transfer station not found.")
        if origins & destinations:
            raise refuse("Error: 出发地与到达地相同。同城两站之间请把 fromScope 和 toScope 设为 exact。")
        trips = self.transfers(day, origins, destinations, middle - origins - destinations, showWZ)
        trips = self.chosen(trips, trainFilterFlags, earliestStartTime, latestStartTime, sortFlag, sortReverse, limitedNum)
        if format == "json":
            return dumped(trips)
        if not trips:
            return "很抱歉，未查到相关的列车余票。"
        shown = "出发时间 -> 到达时间 | 出发车站 -> 中转车站 -> 到达车站 | 换乘标志 |换乘等待时间| 总历时\n\n"
        for trip in trips:
            change = trip["middle_station_name"] + ("" if trip["same_station"] else f" -> {trip['ticketList'][1]['from_station']}")
            shown += f"{trip['start_date']} {trip['start_time']} -> {trip['arrive_date']} {trip['arrive_time']} | {trip['from_station_name']} -> {change} -> {trip['end_station_name']} | "
            shown += f"{'同车换乘' if trip['same_train'] else '同站换乘' if trip['same_station'] else '换站换乘'} | {trip['wait_time']} | {trip['lishi']}\n\n"
            shown += "\t" + self.lines(trip["ticketList"]).replace("\n", "\n\t") + "\n"
        return shown

    def transfers(self, day: date, origins: set[str], destinations: set[str], middle: set[str], standing: bool) -> list[dict[str, Any]]:
        """The ways with one change on ``day``, the shortest first."""
        start, found = datetime.combine(day, time()), {}
        for train, run, at in self.boardings(origins, start, start + timedelta(minutes=1439)):
            whole = [self.ticket(train, run, at, end) for end in self.ends(train, at, destinations)]
            if any(self.free(ticket, standing) for ticket in whole):
                continue
            for change in self.ends(train, at, middle):
                lands, first = self.moment(train, run, change, 0), self.ticket(train, run, at, change)
                if not self.free(first, standing):
                    continue
                here = train["stops"][change]["station_code"]
                nexts = [(train, run, change)] if whole else []
                nexts += [(other, after, stop) for other, after, stop in self.boardings(middle & set(self.cities[self.stations[here]["city"]]), lands + IN_STATION, lands + LONGEST) if other is not train]
                for other, after, stop in nexts:
                    leaves = self.moment(other, after, stop, 1)
                    there = other["stops"][stop]["station_code"]
                    if there != here and leaves < lands + IN_CITY or not self.on_sale(leaves.date()):
                        continue
                    for end in self.ends(other, stop, destinations):
                        second = self.ticket(other, after, stop, end)
                        early = other is not train and any(
                            other["stops"][at_first]["station_code"] in origins and self.moment(train, run, at, 1) <= self.moment(other, after, at_first, 1) < start + timedelta(1) and self.free(self.ticket(other, after, at_first, end), standing)
                            for at_first in range(stop)
                        )
                        if self.free(second, standing) and not early:
                            key = (train["train_no"], at, run["date"], other["train_no"], after["date"], end)
                            best = (there == here, leaves - lands)
                            if key not in found or best > found[key][0]:
                                found[key] = best, self.trip(first, second, leaves - lands, self.moment(other, after, end, 0) - self.moment(train, run, at, 1))
        return sorted((trip for _, trip in found.values()), key=lambda trip: (SORTS["duration"](trip), SORTS["startTime"](trip)))

    def trip(self, first: dict[str, Any], second: dict[str, Any], wait: timedelta, whole: timedelta) -> dict[str, Any]:
        minutes = int(wait.total_seconds()) // 60
        return {
            **{"lishi": hours(whole), "start_time": first["start_time"], "start_date": first["start_date"], "middle_date": second["start_date"], "arrive_date": second["arrive_date"], "arrive_time": second["arrive_time"]},
            **{"from_station_code": first["from_station_telecode"], "from_station_name": first["from_station"], "middle_station_code": first["to_station_telecode"], "middle_station_name": first["to_station"]},
            **{"end_station_code": second["to_station_telecode"], "end_station_name": second["to_station"], "start_train_code": first["start_train_code"]},
            **{"first_train_no": first["train_no"], "second_train_no": second["train_no"], "train_count": 2, "ticketList": [first, second]},
            **{"same_station": first["to_station_telecode"] == second["from_station_telecode"], "same_train": first["train_no"] == second["train_no"]},
            "wait_time": (f"{minutes // 60}小时" if minutes >= 60 else "") + f"{minutes % 60}分钟",
        }

    def get_train_route_stations(self, trainCode: str, departDate: str, format: str) -> str:  # noqa: N803
        day, code = day_of(departDate).isoformat(), trainCode.strip().upper()
        train = next((
            train for train in self.state["trains"]
            if code in {train["train_code"], *(stop.get("train_code") for stop in train["stops"])} and day in [run["date"] for run in train["runs"]]
        ), None)
        if train is None:
            raise refuse("很抱歉，未查询到对应车次。请核对车次，日期应为列车从始发站出发的日期。")
        clocks, last, rows = self.clocks[train["train_no"]], len(train["stops"]) - 1, []
        for at, (stop, (arrives, _)) in enumerate(zip(train["stops"], clocks, strict=True)):
            rows.append({
                **{"station_name": self.stations[stop["station_code"]]["station_name"], "station_train_code": self.code(train, at)},
                **{"arrive_time": stop.get("arrives", "----"), "start_time": stop["departs"] if at < last else stop["arrives"]},
                **{"lishi": hours(timedelta(minutes=arrives - clocks[0][1])), "arrive_day_str": ARRIVES[arrives // 1440]},
            })
        cool = train.get("air_conditioned", True)
        if format == "json":
            return dumped([{"train_class_name": train["train_class_name"], "service_type": "1" if cool else "0", "end_station_name": rows[-1]["station_name"]} | rows[0], *rows[1:]])
        shown = f"{rows[0]['station_train_code']}次列车（{train['train_class_name']} {'有空调' if cool else '无空调'}）\n站序|车站|车次|到达时间|出发时间|历时(hh:mm)\n"
        return shown + "".join(f"{at}|{row['station_name']}|{row['station_train_code']}|{row['arrive_time']}|{row['start_time']}|{row['arrive_day_str']} {row['lishi']}\n" for at, row in enumerate(rows, 1))
