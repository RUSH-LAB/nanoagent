# Specification: the simulated Google Maps app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-maps`, `apps/google-maps/`.

## Connector

**The Model Context Protocol project's Google Maps server**, `src/google-maps/index.ts`, https://github.com/modelcontextprotocol/servers-archived at `9be4674d` (MIT, LICENSE kept). Toolathlon's tasks use these 7 tools; its own server keeps their names, inputs and answers.

Google's own server, Maps Grounding Lite (developers.google.com/maps/ai/grounding-lite/reference/mcp), publishes its tools, but has no place details (phone, reviews), no reverse geocoding, no distance matrix, and its routes have no steps. Toolathlon's tasks need these.

## Tools: all 7, read-only

`maps_geocode, maps_reverse_geocode, maps_search_places, maps_place_details, maps_distance_matrix, maps_elevation, maps_directions`

## Rules and sources (developers.google.com/maps/documentation, read 2026-12-25)

| Rule | Page |
|---|---|
| Search: ordered by relevance, 20 results, a circle is preferred and does not exclude, radius at most 50,000 m | places/web-service/legacy/search-text |
| Unknown place id: NOT_FOUND. `open_now` is for the current time; hours are text, one line a day | places/web-service/legacy/details |
| Geocoding takes an address or a landmark, not coordinates; nothing found is ZERO_RESULTS | geocoding/guides-v3/requests-geocoding |
| Reverse geocoding gives the closest address within a tolerance | geocoding/guides-v3/requests-reverse-geocoding |
| An end of a route is `place_id:...`, coordinates or an address; coordinates snap to the nearest road; driving unless said; without `alternatives`, one route | directions/get-directions |
| 25 origins, 25 destinations, 100 pairs at most; a pair's own status | distance-matrix/usage-and-billing, distance-matrix/distance-matrix |
| Distances are in the units of the origin's country, `value` always in metres and seconds | directions/get-directions |
| 512 points at most; DATA_NOT_AVAILABLE; resolution is left out when unknown | elevation/requests-elevation |

## Data a case supplies

```json
{"places": [{"place_id": "ChIJ_louvre", "name": "Louvre Museum", "formatted_address": "75001 Paris, France", "location": {"lat": 48.8606, "lng": 2.3376},
             "types": ["museum", "tourist_attraction"], "address_components": {"locality": "Paris", "country": ["France", "FR"], "postal_code": "75001"},
             "rating": 4.7, "website": "https://www.louvre.fr", "elevation": 35.2, "aliases": ["Musée du Louvre"],
             "opening_hours": {"Monday": ["09:00-18:00"], "Tuesday": [], "...": []},
             "reviews": [{"author_name": "Ana", "rating": 5, "text": "...", "date": "2026-01-05"}]}],
 "routes": [{"from": "ChIJ_louvre", "to": "ChIJ_notre_dame", "mode": "walking", "distance": 1600, "duration": 1260, "summary": "Quai du Louvre",
             "steps": [{"instructions": "Head <b>east</b> on Quai du Louvre", "distance": 1600, "duration": 1260}]}]}
```

A route goes one way; `"both_ways": true`, without steps, is the same both ways. The app works no route out.

## Not documented, and our choice

- A route the data lacks is refused by name, with the modes there are; in a matrix that pair is ZERO_RESULTS and `error_message` names it. No distance is computed.
- An address must fit one place, by all its words; several or none is refused, naming the nearest candidates. Google may answer with a partial match, and the connector does not show that it is one.
- Coordinates stand for the nearest place within 100 m.
- A search finds a place by any word in its name, aliases, address or types, most words first. "X near Y" looks for X, the nearest to Y first.
- From a place to itself: 0 m, 0 mins.
- Local time of a place is the run's: at midnight.
- Miles in the US, UK, Liberia and Myanmar.

## After the review of 2026-12-25

Everyday words for kinds of place; an area is found only when it is a place of the data; house numbers count; "near" is understood or refused; null and empty optional arguments are as if left out; loading fails when a mode has one direction only and no `one_way`. The docstring of apps/google-maps/app.py has the rules as built.
