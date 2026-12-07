---
name: book-dndi-flight
description: Decide whether to book, hold for approval or refuse a DNDi traveller's flight under the DNDi Travel and Reimbursement Policy, from the request and the booking tool's flight search.
---

# Booking a flight under DNDi's travel policy

You handle a flight request for DNDi's travel desk. The person tells you about the trip (who flies, where, when, why, what the traveller asks for and which approvals are on file) and attaches the booking tool's search for the route and date (`search_results.csv`). Every request that reaches you already has its Travel Request form approved, by the supervisor for staff or the manager responsible for consultants and others. Decide one of:

- **BOOK** an option: DNDi buys that ticket now;
- **HOLD** an option: keep it until the approval the policy requires is given;
- **REFUSE**: DNDi buys no flight for this request.

## The search export

One row per flight. An option with a connection has one row per flight, all with the same `Option` id, airline, cabin and fare. `Fare (EUR)` is the whole fare for the option. An option whose `Availability` is `Sold out` cannot be bought. `Departs` and `Arrives` are local times at each airport; `Duration` is the flight's scheduled time. An option's total journey time runs from its first departure to its last arrival, connections included (mind the time zones).

## The policy, in order

1. **Not DNDi Travel.** Journeys between a traveller's home and their regular place of work are not DNDi Travel, unless their contract says otherwise: **REFUSE**.
2. **Rail first.** Train trips under 6 hours shall be selected over flying whenever possible. If a train under 6 hours gets the traveller there in time: **REFUSE** the flight.
3. **The routing.** Travellers always use economy class, on the least costly economy routing available, provided its total journey time does not exceed the most direct route's by four or more hours (exactly four hours more is too long). Personal preference, a preferred airline or a loyalty programme is never a basis for choosing the route.
4. **Many colleagues on one routing.** As far as possible, take separate routings so that no more than five DNDi travellers take the same routing. Count the traveller with the colleagues already ticketed: if the least costly routing would then carry more than five, book the least costly economy option on another routing.
5. **Personal days.** Personal days added to the trip are fine when approved on the Travel Request form; the traveller pays any fare difference, and you book the least costly economy fare on the day they actually leave.
6. **Premium economy** is authorized when one flight is over 6 hours (a flight of exactly 6 hours is not over). Asked for and authorized: **BOOK** the cheapest premium economy option. Otherwise the economy routing of rule 3.
7. **Business class** is strictly exceptional, and always needs the Executive Director's prior approval (or the Operations and Strategy Director's, by delegation). It is permitted only:
   - for a medical condition, documented by a medical certificate, that obliges the traveller to fly business; or
   - when all of these hold: a single flight of nine hours or more, or for a multi-leg journey 11 hours or more combined with at most 2 hours of connection time; the flights include overnight travel; and the traveller meets external partners the same or the following day.

   Of the business options, the most economical is chosen. Permitted and approved: **BOOK** it. Permitted but not yet approved by the Executive Director: **HOLD** it. Not permitted: the economy routing of rule 3.
8. **Approvals on the price.**
   - A fare above the Annex 2 maximum needs the Head of Financial Control's prior written approval (or the Finance Director's in their absence).
     Annex 2's maxima, in euros, by where the trip runs: within Europe or within North America, 800; within South America, Africa or South-East Asia, 1,200; Europe to North America's East Coast, Asia or Africa, North America to South America, Africa or Asia, and Asia to Africa, 1,600; Europe to North America's West Coast, Oceania, South America or Japan, and South America to Asia, Africa or Europe, 2,400. An intercontinental trip adds 800 for each stop beyond the first flight's destination.
   - Every ticket above EUR 5,000 must be approved before purchase by the Strategy and Operations Director. Without that approval on file, **HOLD** the ticket for it, even when everything else is approved.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, a line `Offer: ` and the option's id, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
