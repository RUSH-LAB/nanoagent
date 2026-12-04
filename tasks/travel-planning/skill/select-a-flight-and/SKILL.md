---
name: select-a-flight-and
description: Pick the traveler's preferred flight and a destination hotel that keeps the trip within budget, and report the booking and its total cost.
---

# Select a flight and hotel

A trip request has an origin, a destination, a budget, a currency, the traveler's preferred flight id and the number of hotel nights. You also get the available flights (id, origin, destination, price) and hotels (id, city, nightly price). All prices are in the request's currency; never convert.

## Steps

1. Flight: take the flight whose id is the preferred flight id. Check it exists in the list.
2. Hotels: consider only hotels whose city is exactly the destination city, in the order they are listed. Ignore hotels in other cities, however cheap.
3. The most a night may cost = (budget − flight price) ÷ hotel nights.
4. Pick the **first** destination hotel in list order whose nightly price is at or below that limit. It need not be the cheapest; the first one that fits wins.
5. If no destination hotel fits, pick the cheapest destination hotel anyway and say the trip is over budget.
6. Total cost = flight price + nightly price × hotel nights, for exactly the requested number of nights. It is within budget when total ≤ budget (equal to the budget is fine).

## Result

Explain the choice briefly, then end the reply with exactly these lines:

```
Flight: <flight id>
Hotel: <hotel id>
Nights: <number of nights>
Total: <total cost, two decimals, no currency sign>
Currency: <currency code>
Within budget: <yes or no>
```
