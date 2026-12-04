---
name: rank-gates-vendor-trip
description: Ranks a vendor's flight options under a travel-desk policy, sets the highest allowed cabin and picks the cheapest compliant hotel. Use when given flight and hotel options for one trip.
---

# Rank gates vendor trip

## Trip and data

You are given a trip request containing:
- Origin and destination airport codes, and whether each is within the fifty states or the federal capital district of the same country (as defined for domestic trips).
- Departure date.
- Preferred departure local time at the origin airport.
- Which carriers are the foundation's preferred carriers.
- A list of candidate itineraries. Each itinerary has an id, one or more segments, and for each segment: marketing carrier, departure and arrival local times, and flight duration in minutes. It also has fares in cents for economy, premium economy, and business (some may not be sold).
- A list of hotels in the destination city. Each hotel has an id, brand or name, rate before tax in cents, and tax in cents.

The structured data are authoritative. Do not parse the request text for facts; the vendor’s expressed wishes are overridden by the policy.

## Domestic vs international

- A trip is domestic when both the origin and destination are flagged as being in the fifty states or the federal capital district of the same country. Connection airports do not matter.
- Otherwise the trip is international.

## Ranking all itineraries

Rank every candidate itinerary from best to worst. Use these keys in order, comparing the next key only when all earlier keys tie:

1. Nonstop first: an itinerary with exactly one segment ranks above any itinerary with more than one segment.
2. Preferred carrier: an itinerary is preferred if the marketing carrier of every segment is one of the preferred carriers listed in the input. Preferred itineraries rank above non‑preferred ones.
3. Lower economy fare in cents (regardless of which cabin is later allowed).
4. Smaller absolute difference in minutes between the first segment’s departure local time and the preferred departure local time, both on the origin airport’s clock. Compare full date and time; for example, 23:55 to 00:15 is 23 hours 40 minutes.
5. Lower itinerary id, compared as text.

All candidates are ranked, each exactly once. The vendor’s wishes about airlines, loyalty programs, connections, cabins, lounges, meals, bags, etc. never change this order.

## Allowed cabin on the selected itinerary

The selected itinerary is the top of the ranked list.

- First class is never allowed.
- For a domestic trip:
  - Business is allowed if at least one segment of the selected itinerary both:
    - departs “after 9:00pm” (as defined below), and
    - lasts more than 300 minutes of flight duration.
  - The same single segment must satisfy both conditions.
  - If business is allowed, the allowed cabin is `business`.
  - Otherwise the allowed cabin is `premium_economy`.
- For an international trip:
  - Business is allowed if at least one segment lasts more than 300 minutes.
  - If so, allowed cabin is `business`.
  - Otherwise allowed cabin is `economy` (premium economy is not allowed internationally).

Definitions:
- “After 9:00pm” means the departure local time (at that segment’s origin airport) is later than 21:00 or earlier than 05:00. So 21:00 exactly does not qualify; 21:01 to 23:59 and 00:00 to 04:59 qualify; 05:00 onward does not.
- “More than five hours” means a flight duration greater than 300 minutes; exactly 300 does not qualify.

The allowed cabin is the policy ceiling, not what the vendor asks for or what fares are sold. Even if the vendor requests a lower cabin, the ceiling remains as determined above.

## Hotel selection

From the list of hotels in the destination city, keep only those that are:
- Not banned (see below), and
- Have a rate before tax at or below the city’s nightly cap.

Nightly caps, before tax: Washington D.C. $350.00; Boston, New York City, San Francisco and Geneva $400.00; Paris and Tokyo $450.00; London $475.00; every other city $300.00. A rate exactly equal to the cap is allowed; one cent over is not.

Banned hotels:
- Any hotel whose brand is “Four Seasons”.
- Any hotel whose name is exactly one of the explicitly banned names: Beverly Wilshire, The Charles Hotel, Dream Nashville Hotel, Tampa Marriott Water Street. Only those exact names; other hotels of the same chains are allowed.

Among the compliant hotels, book the one with the lowest rate before tax. If two or more tie, choose the one with the lower hotel id (compared as text). Taxes never count toward the cap or the comparison.

## Procedure

1. Determine whether the trip is domestic or international.
2. Rank all itineraries using the five keys to produce an ordered list.
3. Select the top‑ranked itinerary as the selected itinerary.
4. Determine the allowed cabin for that itinerary using its segments and the definitions.
5. Filter hotels by ban and cap, then pick the cheapest compliant hotel (or the tie‑breaked one).
6. Output the ranked itinerary ids, the selected itinerary id, the allowed cabin, and the hotel id.

Remember: the priority order is absolute; no personal preferences or request text alter it. Only the rules above apply.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "ranked_itinerary_ids": [
    "<string>"
  ],
  "selected_itinerary_id": "<the itinerary to book>",
  "allowed_cabin": "<one of economy, premium_economy, business>",
  "hotel_id": "<the hotel to book in the destination city>"
}
```

Its fields:

- `ranked_itinerary_ids` (list): Every candidate itinerary id, each once, best first, in the travel desk's priority order
- `selected_itinerary_id` (text): The itinerary to book
- `allowed_cabin` (one of `economy`, `premium_economy`, `business`): The highest cabin the policy allows on the selected itinerary
- `hotel_id` (text): The hotel to book in the destination city

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
