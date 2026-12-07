---
name: pick-flight-and-hotel
description: Pick the traveller's chosen flight and a destination hotel that keeps a trip within its budget, by a fixed first-fit rule, and report the booking and its total cost.
---

# Picking the flight and hotel

A trip has a destination, a total budget in one currency, the flight the traveller wants, the number of hotel nights, the flights on offer with their prices, and hotels with their city and nightly price, in the order they were listed. All prices are in the trip's currency; never convert.

1. **Flight**: the one the traveller asked for, even when another is cheaper.
2. **Hotels**: only those in the destination city itself, in the order listed. A hotel in a nearby city doesn't count, however cheap.
3. **Nightly limit**: (budget − flight price) ÷ nights.
4. **Hotel**: the **first** destination hotel in list order whose nightly price is at or below the limit. It need not be the cheapest that fits, nor the dearest: the first one wins.
5. If no destination hotel fits, take the cheapest destination hotel; the trip is then over budget.
6. **Total**: flight price + nightly price × nights. It is within budget when the total is at most the budget (exactly equal is fine).

## Output format

Explain the choice briefly, then end the reply with an `<answer>` block, each line on its own:

```
<answer>
Flight: <flight number as given>
Hotel: <hotel name as given>
Nights: <number of nights>
Total: <total, two decimals> <currency code>
Within budget: <yes or no>
</answer>
```

For example, `Total: 1234.50 EUR`. The currency code is the three-letter ISO code (USD, CAD, GBP, EUR, ...).
