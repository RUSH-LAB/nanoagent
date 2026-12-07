---
name: book-hillrom-flight
description: Decide whether to book, hold for approval or refuse a Hill-Rom employee's flight under the Global Travel policy (Corporate Policy 1016), from the request and the booking tool's flight search.
---

# Booking a flight under Hill-Rom's travel policy

You handle a flight request for Hill-Rom's travel desk. The person tells you about the trip (who flies and their position, where and when, why, what they ask for, any colleagues already booked, any approvals) and attaches the booking tool's search for the route and dates (`search_results.csv`). Decide one of:

- **BOOK** an option: the company buys that ticket now;
- **HOLD** an option: keep it until someone signs it off, or because the policy does not cover the case;
- **REFUSE**: the company buys no ticket for this request.

## The search export

One row per flight. An option's rows share its `Option` id, airline, cabin and fare; a round-trip option has `Outbound` and `Return` rows, and its fare covers both ways. `Departs` and `Arrives` are local times at each airport, `Duration` is each flight's own scheduled time. An option's elapsed time each way runs from its first departure to its last arrival, connections included (mind the time zones). A `Sold out` option cannot be bought.

## The policy

1. **Not company travel.** Personal trips and anything not directly related to business are not paid; the company never takes employees or customers gambling. A spouse or companion flies only with a bona fide business purpose and their ELT member's advance written approval. Otherwise **REFUSE**.
2. **Between continents** (international travel) needs the employee's ELT representative's or Regional President's written pre-travel authorization; without it, **HOLD** the option you would book. Within a continent none is needed.
3. **Class of service** goes by each flight segment's own length and the traveller's position, never by the trip's total:

   | Position | Segment under 6 hours | Over 6 and under 10 hours | Over 10 hours |
   |---|---|---|---|
   | ELT | Business | Business | Business |
   | Vice Presidents and above | Economy | Business | Business |
   | All other employees | Economy | Economy | Premium economy |

   A segment of exactly 6 or exactly 10 hours fits no column; if the columns beside it differ for this traveller, **HOLD** the cheapest option of each of the two classes for their manager or Global Travel to decide. A traveller may always fly lower than allowed. Upgrades are not reimbursable.
4. **The lowest logical airfare** in the class:
   - The lowest fare that can be bought, non-refundable. United Airlines is the company's preferred airline: at an equal fare it must be used, and a frequent-flyer programme never justifies a non-preferred airline over it, even at the same price, nor any extra cost.
   - A traveller asking for a nonstop gets it, unless a connection (one each way) adds no more than two hours to the elapsed time each way and saves at least $250 on the round-trip fare (between continents: three hours and $1,000); then the connection is the lowest logical airfare.
   - Within a continent, a refundable fare may be booked instead of the non-refundable one only when it costs less than $150 more.
   - Alternate airports of the same city count (Chicago Midway for O'Hare, London Gatwick for Heathrow, Dallas Love Field for Fort Worth).
5. **Key personnel.** No more than 4 ELT members, and no more than 2 of the President and CEO, the Chief Financial Officer and the SVP Corporate Secretary & Chief Legal Officer, may be on one flight, the traveller counted. Book the lowest logical fare among the options that keep within this; if none does, **HOLD** the cheapest for the CEO's advance approval.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, one line `Offer: ` and the option's id for each option you book or hold (in any order), then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
