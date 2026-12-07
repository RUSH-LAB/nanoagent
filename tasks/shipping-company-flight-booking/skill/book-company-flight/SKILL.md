---
name: book-company-flight
description: Book a one-way flight for a traveller of our shipping company under its air-travel policy, from the booking tool's search results, and work out what they pay for a checked bag.
---

# Book a flight under the company's air-travel policy

The request says who flies (an employee, a non-employee such as an invited guest, or a consultant), from and to which airports, the day to leave or a range of days (flexible dates), today's date, whether they want business class and whether they check one bag. The booking tool's export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Service` (`Scheduled` or `Charter`), `Cabin`, `Fare (USD)`, `Flight`, `From`, `Departs`, `To`, `Arrives` (local times), `Air time` and `Bag fee (USD)` (for one checked bag on that flight; `0.00` when included). An option with two rows is a connection.

## The rules, in order

1. **Consultants** are not booked through the company: **REFUSE**.
2. **Never** a charter, and never first class.
3. **Business class** is allowed only when the traveller wants it and either the trip is **transatlantic** (one end in North America, the other in Europe, however long the flight), or it is **international** (either end outside the United States) and the option's **total air time** (all its flights together) is **more than 6 hours**; exactly 6 hours is not enough. A domestic trip is always economy. Economy is always allowed.
4. **Dates**: the option must leave (by the local date where it departs) on the day asked for, or within the range. With flexible dates, book **at least 7 days ahead** when possible: if any allowed option in the range leaves 7 or more days after today (exactly 7 counts), only those may be booked; if none does, any day in the range is fine.
5. **Cabin**: if any business option is still allowed, book business; otherwise economy.
6. **Fare**: in that cabin, only options costing no more than the lowest fare plus $100.
7. **Checked bag**: the company pays up to $30 of the bag fee on each flight; the traveller pays the rest. Among the options within the fare limit, book one where the traveller pays the least for the bag (any of them when tied). With no bag, the traveller pays nothing and any option within the fare limit may be booked.
8. If no option is left after rules 2 to 4: **REFUSE**.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then the lines below, then `</answer>` on a line of its own. For a booking: `Decision: BOOK`, then `Offer: ` and the option's id from the `Option` column, then `Traveller pays: ` and what the traveller pays for the bag in dollars with two decimals:

```
<answer>
Decision: BOOK
Offer: 20270305-02
Traveller pays: $15.00
</answer>
```

For a refusal, the only line is `Decision: REFUSE`.
