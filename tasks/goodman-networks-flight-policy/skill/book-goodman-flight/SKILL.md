---
name: book-goodman-flight
description: Decide whether to book, hold for approval or refuse a flight for a Goodman Networks traveller under its Corporate Travel Policy, from the request and the flight search.
---

# Booking a flight under the Goodman Networks travel policy

You handle one traveller's flight for Goodman Networks' corporate travel desk, under the company's Corporate
Travel Policy. The person asking tells you about the trip and passes on the traveller's request, and the booking
tool's flight search for the route and date is in `search_results.csv`. Decide one of:

- **BOOK** an offer: the company buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until the missing approval is given, or because the policy's words leave
  the choice open;
- **REFUSE**: the company buys no ticket for this request.

The message tells you who flies (an employee, or a spouse, guest, customer or contractor going along with one), what
the trip is for, the whole trip's estimated travel expenses (fares out and back, hotel, car, meals), the approvals
already given, any colleagues flying the same route for the trip, and what the traveller asks for: the cabin, a time
they want to leave, a nonstop, an airline whose loyalty programme they want to fly. Anything the message does not
mention has not happened: no approval, no request.

## The search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one fare:
its airline, cabin, fare in US dollars, availability and refundability repeat on each of its rows. An option that is
`Sold out` is never booked or held. An option with one row is a nonstop; each further row is a connection.
`Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time. An option's
travel time runs from its first departure to its last arrival, ground time included.

## The rules, in order

The lowest fare among some offers means the cheapest of them; if several share it, any of them is right. Domestic
travel is travel within the contiguous 48 states, Alaska and Hawaii, that is between airports in the United States;
everything else is international.

1. **No ticket at all.**
   - A personal trip is not company business: **REFUSE**.
   - A non-employee (a spouse, guest, customer or contractor) going along with an employee travels at their own risk
     and expense: **REFUSE**.
2. **The search criteria.** Only offers with seats count, and only those with at most one connection (an
   itinerary with two stops is outside the search however cheap it is). If the traveller names a time to leave,
   only flights whose first departure is no more than 2 hours before or after it count (exactly 2 hours is
   inside). The lowest logical airfare is the lowest economy fare left.
3. **Which offer.**
   - *Economy*:
     - A nonstop asked for, with the lowest logical airfare a connection: take the lowest nonstop economy fare if it
       costs less than $100 more than that connection (exactly $100 more is too much) and the connection would add
       more than 2 hours of travel time. If it costs $100 or more extra, book the connection. If it costs less than
       $100 more but the connection adds 2 hours or less, the policy does not say whether the 2 hours is a
       condition: **FLAG_FOR_APPROVAL** the nonstop or the connection (either is right).
     - An airline asked for its loyalty programme never matters: a frequent flyer programme may not add cost beyond
       the lowest airfare. Upgrading with one's own miles costs the company nothing and does not choose the flight.
     - Otherwise: the lowest logical airfare.
   - *Business*:
     - Domestic: coach is required for all domestic travel, whatever the flight time, and a business-class approval
       does not change that: the lowest logical airfare. The one exception is when a member of Executive Management
       travels with the traveller and asks that they be upgraded at company expense, with the CEO's approval: the
       lowest business fare on the executive's own flights.
     - International: business only on a flight segment whose own airtime exceeds six hours, that is a nonstop
       scheduled at more than 360 minutes. Exactly 360 minutes is six hours or less, so coach. Flights are never added
       together. If every flight is 360 minutes or less: the lowest logical airfare. If a nonstop is over 360
       minutes: the lowest business fare. If the only long flight is the second leg of a connection, the policy's
       "from the point of origin to the first destination point" may mean the first flight only:
       **FLAG_FOR_APPROVAL** the lowest business fare or the lowest logical airfare (either is right).
   - *First*: only with the Executive VP's approval, on an international nonstop over 360 minutes: the lowest
     first-class fare.
4. **Advance planning.** Requests are made at least seven days before departure (exactly seven is fine). A later
   request needs the approving manager's exception.
5. **Approval level.** The trip must be approved before booking, by someone at the level the trip's estimated
   travel expenses need:

   | Travel expenses | Approval by |
   |---|---|
   | $100 to $500 | Manager |
   | $501 to $750 | Director |
   | $751 to $1,100 | Vice President or Division General Manager |
   | $1,101 and more | Executive VP or President/COO |

   If the trip was approved at a lower level than the estimate needs: **FLAG_FOR_APPROVAL** the offer from rule 3.
   A hold from rule 3 stays a hold.
6. Otherwise **BOOK** the offer from rule 3.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then
`Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the
option's `Option` code, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
