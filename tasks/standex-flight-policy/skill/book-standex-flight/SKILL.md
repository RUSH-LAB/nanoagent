---
name: book-standex-flight
description: Decide a one-way flight booking for a Standex traveller under the company travel policy, from the booking tool's search results, and whether to book, hold for approval or refuse.
---

# Book a flight under the Standex travel policy

The request says who flies (an employee, or an employee's spouse or companion), why, from where to where, on which day, today's date, the cabin they want, any wish (a time to leave, an airline, a nonstop, a changeable fare) and any sign-off already given. The booking tool's export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Cabin`, `Fare (USD)`, `Availability`, `Refundable`, `Flight`, `From`, `Departs`, `To`, `Arrives` (local times) and `Duration`. An option with two rows is a connection. Only options that are `Available` can be bought. Each booking is one one-way ticket.

## Who is covered

- **A spouse or companion**'s travel is not reimbursable: **REFUSE**. The only exception is a trip with a specific business purpose (a customer event) approved in advance by the group president or the chief financial officer: then book the lowest economy fare.
- **A personal trip** by an employee is never put on the company account: **REFUSE**.

## Cabin

- **Business** may be booked only when every flight of the option is **10 hours (600 minutes) or more**: then the cheapest such business fare. Otherwise the lowest economy fare. (An exception granted by the Group VP of Finance or the CFO, with a doctor's note on file, allows the cheapest business fare on a shorter flight.)
- **Premium economy** may be booked only when every flight of the option is **3 hours (180 minutes) or more**: then the cheapest such premium fare. When every flight is under 3 hours, the lowest economy fare. When one flight is 3 hours or more and another is under, the policy is unclear: **HOLD** the premium fare.
- Upgrades are never paid for.

## Economy: the lowest logical airfare

The traveller takes the lowest economy fare, with these wishes weighed:

- **A changeable (refundable) fare** only when the travel plans may change: the cheapest refundable economy fare.
- **An airline of their choice** only when it costs no more than the lowest fare offered; otherwise the lowest fare. Never a dearer airline for miles or points.
- **A time to leave**: take the cheapest nonstop near that time, and any cheaper connection. The connection is the lowest logical fare when it saves **$200 or more**, takes **no more than 2 hours longer** from first departure to last arrival, and leaves **within 2 hours of the requested time** (landing within 2 hours of the nonstop): book it. A connection failing these is not; book the nonstop. If the traveller explicitly declines connections while a connection passes them, the policy pulls both ways: **HOLD** the nonstop.

## Approval of the ticket

A ticket costing **$7,500 or more** (exactly $7,500 counts) needs a **supervisor's approval before it is bought**. With that approval on file, book it; without it, **HOLD** it for the supervisor.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's id from the `Option` column, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
