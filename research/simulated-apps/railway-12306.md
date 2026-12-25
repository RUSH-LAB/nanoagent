# apps/railway-12306: China Railway 12306 (read-only)

**Connector.** Joooook/12306-mcp at 8c8469e8 (0.3.11, MIT), 2,582 stars, all 8 tools: get-current-date, get-stations-code-in-city, get-station-code-of-citys, get-station-code-by-names, get-station-by-telecode, get-tickets, get-interline-tickets, get-train-route-stations. Descriptions are Chinese, as are most answers. Left out: its resource with all stations (runs serve tools only). It buys, refunds and holds nothing.

**From 12306's pages.** Tickets go on sale 15 days ahead, today included, and 30 for trains after 30 December 2026: `presale_days` in the data. One change of trains, only some shown. No ticket shown unless it is left for the whole way.

**Ours, marked in the docstring.** Tickets left = the least on any section; 20 or more shown as 有; price = through_prices, else the sum of sections; the last presale day is not open at midnight; transfers of 20 minutes in a station, 60 between stations of a city, 12 hours at most; same-train split only when the whole way is sold out.

**What a case supplies.** Stations (name without 站, three-letter code, city), trains with stops and clock times, seats with section prices, runs with tickets left on each section.
- Put real prices of the ways the task looks at in through_prices: real fares are often not the sum of their sections.
- Give each city the station of its own name when the real city has one (北京, 上海), even if no train of the case stops there: get-station-code-of-citys finds the city only by it.
- Date no case in the second half of December 2026, when 12306 has two presale periods at once.
- A day on which no train runs is refused. A day with some trains is taken as complete, so give every train the answer depends on, and also the next day's when a transfer can run past midnight.
- Text answers give the arrival time and the duration, not the arrival day; json gives both.

**Good traps.** 北京 means all its stations, 上海虹桥 only one; a cheaper or faster train sold out on one section; only standing room; an overnight train that arrives the day after next; a transfer between two stations of a city; a train that boards after midnight, whose route is under the day before; a date beyond the presale.

**Example.**
```json
{"presale_days": 15,
 "stations": [{"station_name": "北京", "station_code": "BJP", "city": "北京"}, {"station_name": "上海", "station_code": "SHH", "city": "上海"}, {"station_name": "南京", "station_code": "NJH", "city": "南京"},
  {"station_name": "北京南", "station_code": "VNP", "city": "北京"}, {"station_name": "南京南", "station_code": "NKH", "city": "南京"}, {"station_name": "上海虹桥", "station_code": "AOH", "city": "上海"}],
 "trains": [{"train_no": "24000000G10A", "train_code": "G101", "train_class_name": "高速", "flags": ["复兴号"],
   "stops": [{"station_code": "VNP", "departs": "08:00"}, {"station_code": "NKH", "arrives": "11:20", "departs": "11:23"}, {"station_code": "AOH", "arrives": "12:30"}],
   "seats": [{"seat": "二等座", "section_prices": [473.5, 139.5], "through_prices": [{"from": "VNP", "to": "AOH", "price": 576}]}],
   "runs": [{"date": "2026-03-10", "left": {"二等座": [5, 30]}}]}]}
```
