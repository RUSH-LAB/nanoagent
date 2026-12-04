---
name: njc-trip-entitlement
description: Computes outbound flight cabins and meal/incidental allowances for a Canadian public-service trip under the toy NJC handbook. Use it when asked to work out those entitlements.
---

# NJC trip entitlement

## What to do

Work out the authorized cabin on each outbound flight segment, the longest continuous air-travel block of the outbound journey in minutes, the currency used for allowances, the meal allowance, the incidental allowance, and the total allowance in minor units. Use the structured facts supplied in the message; the traveller’s narrative is not authoritative.

## Applicable module

If the destination is in Canada or the continental USA, Module 3 applies: every outbound segment is economy, however long it is. Otherwise Module 4 applies, and business class may be authorized as described below.

## Continuous blocks and the threshold

Split the outbound journey at every connection marked as an overnight stop, including a layover treated as equivalent to an overnight stop. Each remaining run of segments is one continuous block. Ordinary connections stay inside their block, however long they are.

Use the supplied minutes for each block: the sum of in-air minutes plus connection minutes, or equivalently the last segment’s arrival time minus the first segment’s departure time in UTC. Do no timezone arithmetic.

A block qualifies only when it exceeds the nine-hour threshold. Exactly nine hours does not qualify. The longest continuous block is the largest qualifying or non-qualifying block in minutes.

## Cabin per outbound segment

The standard cabin is economy.

Under Module 4, for each segment:

- If its block exceeds nine hours, the segment qualifies.
- If the qualifying segment sells business, authorize business.
- If it does not sell business, authorize the highest class it does sell below business: premium economy if sold, otherwise economy.
- Never move to another flight or carrier; the itinerary is fixed.

Every other segment is economy, including all Module 3 segments and Module 4 segments whose block is not over the threshold. Give every outbound segment exactly one cabin, once.

## Meals

Meals are breakfast, lunch and dinner. A meal is claimable when the traveller is in travel status at that meal’s fixed local time. The meal times are fixed: breakfast 07:00, lunch 12:00 and dinner 18:00 local, whatever the traveller’s schedule.

For each travel-status day, claim the meal when the day’s status start is at or before the meal time and the day’s status end is at or after the meal time, inclusive. A missing start means status began on an earlier day; a missing end means it continues past midnight.

Count the supplied travel-status days as listed; each is one calendar day in the traveller’s local time, regardless of time zones or the date line.

No allowance is paid for a provided meal. A meal listed as provided earns nothing, whatever the narrative asks.

## Incidentals

One incidental allowance is paid for each travel-status day or part day. Multiply the number of travel-status days by the daily incidental rate. Part days count as whole days.

## Rates and arithmetic

Use the destination’s allowance row for the whole trip, including the departure and return days. Within that row, use the values for the trip’s accommodation type: separate rates for breakfast, lunch and dinner, and a daily incidental rate.

All amounts are integer minor units of the row’s currency. Do not round, pro-rate, or convert.

The meal allowance is the sum, over all travel-status days, of the individual meal rates for each claimable meal. The incidental allowance is the number of travel-status days times the daily incidental rate. The total allowance is the meal allowance plus the incidental allowance.

## Authoritative facts

The structured facts are the facts. Apply the policy, not the wish. All times and minutes are precomputed; never do timezone arithmetic.

## Out of scope

Ignore the return journey’s cabin, though the travel-status days may cover the return; ignore stays over 30 days and their reduced rates; ignore receipt-based meals, supplements to provided meals, asterisked-rate locations, shift workers’ meal sequence, non-overnight travel, accommodation costs, ground transportation, the “comprehensive review” judgment call, and daily comprehensive or Foreign Service Directive allowances.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "segment_cabins": [
    {
      "segment_id": "<a segment id of the outbound journey>",
      "cabin": "<one of economy, premium_economy, business>"
    }
  ],
  "longest_continuous_air_minutes": <a whole number: the longest continuous air travel block of the outbound journey, minutes>,
  "currency": "<one of CAD, USD, EUR, GBP, JPY, KES, AUD, MXN>",
  "meal_allowance_minor": <a whole number: total meal allowance for the whole trip, hundredths of the currency>,
  "incidental_allowance_minor": <a whole number: total incidental allowance for the whole trip, hundredths of the currency>,
  "total_minor": <a whole number: meal_allowance_minor + incidental_allowance_minor, hundredths of the currency>
}
```

Its fields:

- `segment_cabins` (list): One entry per outbound segment, each segment once, any order
  - `segment_id` (text): A segment id of the outbound journey
  - `cabin` (one of `economy`, `premium_economy`, `business`): The cabin authorized on that segment
- `longest_continuous_air_minutes` (whole number): The longest continuous air travel block of the outbound journey, minutes
- `currency` (one of `CAD`, `USD`, `EUR`, `GBP`, `JPY`, `KES`, `AUD`, `MXN`): The currency the allowances are paid in
- `meal_allowance_minor` (whole number): Total meal allowance for the whole trip, hundredths of the currency
- `incidental_allowance_minor` (whole number): Total incidental allowance for the whole trip, hundredths of the currency
- `total_minor` (whole number): meal_allowance_minor + incidental_allowance_minor, hundredths of the currency

List `segment_cabins` sorted by `segment_id`, A to Z (plain character order, as Python's sorted() gives).

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
