# Baidu Maps (apps/baidu-maps): spec

Connector: github.com/baidu-maps/mcp at aca9b289 (0.2.4, MIT), the maker's own. serverInfo's version is that of the mcp package it locks, 1.9.0.

Tools, 7 of 10: map_geocode, map_reverse_geocode, map_search_places, map_place_details, map_directions_matrix, map_directions, map_weather.
Left out: map_road_traffic (jams of the moment in any shape), map_ip_location, map_poi_extract (a model of Baidu's).

Rules and their pages (lbsyun.baidu.com), our choices and the full form of the data: the docstring of apps/baidu-maps/app.py.

One example of the data:

    {"places": [
       {"uid": "gugong", "name": "故宫博物院", "alias": "故宫|紫禁城", "location": {"lat": 39.924091, "lng": 116.403414}, "province": "北京市", "city": "北京市",
        "citycode": 131, "area": "东城区", "adcode": "110101", "address": "景山前街4号", "tag": "旅游景点;博物馆", "price": "60"},
       {"uid": "home", "street": "上地十街", "number": "10号", "location": {"lat": 40.056878, "lng": 116.30815}, "province": "北京市", "city": "北京市",
        "area": "海淀区", "adcode": "110108"}],
     "routes": [{"from": "home", "to": "gugong", "mode": "driving", "distance": 24600, "duration": 2610, "both_ways": true}]}

Not documented by Baidu, so ours: the wording of a matrix's texts (24.6公里, 43.5分钟), whether steps come unasked, the confidence of a geocoded point.
