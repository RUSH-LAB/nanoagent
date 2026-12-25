# Specification: the simulated Amap (高德地图) app

Written 25 December 2026. Nobody signed in, no key was used, nothing downloaded was run. Branch `app-maps`, `apps/amap/`.

## Connector

**Amap's own server**, the npm package `@amap/amap-maps-mcp-server` 0.0.8 (its author is 高德地图开放平台, lbs.amap.com). Its `package.json` says ISC and it has no licence file, so the app's LICENSE says where the text is from and holds the ISC text. sugarforever/amap-mcp-server (`98733c88`, MIT) is a copy of it in Python with more tools of its own.

## Tools: 11 of 12, read-only

`maps_regeocode, maps_geo, maps_weather, maps_search_detail, maps_bicycling, maps_direction_walking, maps_direction_driving, maps_direction_transit_integrated, maps_distance, maps_text_search, maps_around_search`

Left out: `maps_ip_location`, which needs an IP address no errand has.

## Rules and sources (lbs.amap.com/api/webservice/guide, read 2026-12-25)

| Rule | Page |
|---|---|
| Points are longitude,latitude, 6 decimals at most; a value that is not there is `[]`; a municipality has no `city` in reverse geocoding | api/georegeo |
| Text search: 20 results; the city asked for comes first, others may follow | api-advanced/search |
| Around: 0 to 50,000 m, more is 5,000; this server's own default is 1,000; without keywords food, daily services and buildings, by distance | api-advanced/search |
| Routes: walking up to 100 km, bicycling 500 km; transit needs both cities; a transit `distance` is the walk from end to end | api/direction |
| Distance: up to 100 origins; 0 straight line, 1 driving, 3 walking up to 5 km; `info` says what went wrong with one | api/direction |
| Weather: today and three days, by day and night | api-advanced/weatherinfo |
| The errors' names | tools/info |

## Data a case supplies

```json
{"places": [{"id": "B000A8UIN8", "name": "故宫博物院", "location": "116.397029,39.917839", "address": "景山前街4号", "province": "北京市", "city": "北京市", "citycode": "010",
             "district": "东城区", "adcode": "110101", "type": "风景名胜;风景名胜;世界遗产", "typecode": "110201", "alias": "紫禁城", "rating": "4.9", "cost": "60.00", "opentime2": "周二至周日 08:30-17:00"},
            {"id": "home", "street": "阜通东大街", "number": "6号", "location": "116.480881,39.989410", "province": "北京市", "city": "北京市", "citycode": "010", "district": "朝阳区", "adcode": "110105"}],
 "routes": [{"from": "home", "to": "B000A8UIN8", "mode": "driving", "distance": 14200, "duration": 2400, "steps": [{"instruction": "向南行驶14200米到达目的地", "road": "京密路", "orientation": "南", "distance": 14200, "duration": 2400}]},
            {"from": "home", "to": "B000A8UIN8", "mode": "transit", "distance": 13100, "transits": [{"duration": 3600, "segments": [
              {"walking": {"distance": 500, "duration": 420}, "buslines": [{"name": "地铁14号线(善各庄--张郭庄)", "from": "望京南", "to": "大望路", "distance": 9000, "duration": 1200, "via_stops": ["将台"]}]}]}]}],
 "weather": [{"city": "北京市", "adcode": "110000", "casts": [{"dayweather": "晴", "nightweather": "多云", "daytemp": "5", "nighttemp": "-6", "daywind": "北", "nightwind": "北", "daypower": "≤3", "nightpower": "≤3"}, "..."]}]}
```

A place with `name` is a POI; one with `street` is an address, found by geocoding only. `"both_ways": true` as in Google Maps.

## Not documented, and our choice

- A route the data lacks is refused by name. Only the straight line (type 0) is worked out, on a sphere of 6,371,000 m.
- Points stand for the nearest place within 100 m; reverse geocoding takes one within 1 km.
- Geocoding must fit one place; several are refused by name, since the answer would not tell them apart.
- `city` of maps_geo and `types` of maps_text_search count; the real server drops them unsaid.
- Search ranks by the words found. Around, only those with the most words stay, nearest first.
- `opentime2` is not in Amap's documentation.
- Pinyin city names are refused.

## After the review of 2026-12-25

Everyday words for kinds of place; an area is found only when it is a place of the data; house numbers count; "near" is understood or refused; null and empty optional arguments are as if left out; loading fails when a mode has one direction only and no `one_way`. The docstring of apps/amap/app.py has the rules as built.
