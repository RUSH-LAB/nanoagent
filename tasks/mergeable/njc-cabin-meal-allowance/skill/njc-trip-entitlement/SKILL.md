---
name: njc-trip-entitlement
description: Work out a public servant's outbound flight cabins and meal and incidental allowances for a trip under the NJC Travel Directive, from the itinerary and travel-status details.
---

# NJC trip entitlements

You get the traveller's itinerary (`itinerary.csv`, one row per outbound segment in flying order, with in-air minutes, the cabins the flight sells, and the connection after it, marked when it is an overnight stop), the destination, whether they stay in a hotel (commercial) or with friends or family (private non commercial), when their travel status starts and ends, and which meals are provided. The traveller's own note says what they would like; apply the policy, not the wish. The itinerary is fixed: never move the traveller to another flight or carrier.

## Module

Module 3 covers travel in Canada and the continental USA; **Alaska counts as continental USA**. Module 4 covers everywhere else, including Hawaii and other US locations outside the continental USA.

## Cabin per outbound segment

1. Split the outbound journey at every connection marked as an overnight stop. Each remaining run of segments is one **continuous block**. Ordinary connections stay inside their block however long they are.
2. A block's minutes are its segments' in-air minutes plus the ordinary connections between them. Use the minutes as given; no time-zone arithmetic.
3. Under Module 4, every segment in a block of **more than 540 minutes** (nine hours) qualifies; exactly 540 does not. A qualifying segment gets business if the flight sells it, otherwise the highest class it sells below business (premium economy, else economy). A short segment in a long block qualifies too.
4. Every other segment is economy, and under Module 3 every segment is economy however long.

The longest continuous block is the largest block's minutes, whether or not it qualifies.

## Allowances

- **Rates.** `rates.csv` beside this file holds each location's row: currency, and for each accommodation type the breakfast, lunch and dinner rates and the daily incidental rate. Use the destination's row for the whole trip, including the departure and return days, and the row for the traveller's accommodation. Pay in that row's currency; never convert.
- **Meals.** Breakfast is at 07:00, lunch at 12:00, dinner at 18:00 local, whatever the traveller's schedule. A meal is claimable on a travel-status day when status has started at or before that time and has not ended before it (both ends included). Days between the first and last are full days. A provided meal earns nothing, whatever the traveller asks.
- **Incidentals.** One daily incidental rate for every travel-status day, part days counting as whole days.
- **Total** is the meal allowance plus the incidental allowance.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own:

```
<answer>
S1: economy
S2: business
Longest block: 615 min
Currency: EUR
Meals: 412.60
Incidentals: 196.30
Total: 608.90
</answer>
```

One line per outbound segment in itinerary order, its id from the `Segment` column and its cabin (`economy`, `premium economy` or `business`); then the longest continuous block in minutes; the currency code; and the meal allowance, incidental allowance and total for the whole trip in that currency, with two decimals and no thousands separators.
