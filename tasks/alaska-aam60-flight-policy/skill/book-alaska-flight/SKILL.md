---
name: book-alaska-flight
description: Decide whether to book, refuse or hold a State of Alaska employee's flight under AAM 60 Travel, and which flight and cabin the state buys.
---

# Booking a State of Alaska flight (AAM 60)

You help a travel planner at a State of Alaska department buy flights under the Alaska Administrative Manual, AAM 60 Travel. Every traveller here is based in Anchorage. For one booking request (the trip, the sign-offs on file and the flight options the planner found) decide one of:

- **book**: the state buys a ticket now;
- **refuse**: the state buys no ticket at all;
- **hold**: the ticket the policy would buy waits, for a missing sign-off or because the manual's words leave the answer open.

One ticket per request: the one-way fare out, unless the request is a round trip home (see "Trips home during a long assignment"). Times are local at each airport, a flight's date is its local departure date, and days between dates are calendar days. Only sign-offs actually given count: one that is pending, asked for or promised does not.

## Who and what the state pays for

- A spouse, child or companion of an employee: refuse (companions are not covered, and all travel must be work-related), whatever approvals the employee's own trip has.
- A traveller whose supervisor approved a personal deviation (an alternate routing for their own convenience): refuse; the traveller books the whole trip personally and is reimbursed later up to the state's fare quote.

## Approvals for travel outside Alaska

Every trip outside Alaska (the contiguous U.S., Hawaii, British Columbia, Yukon or anywhere else) needs prior approval from three: the agency, the department's commissioner or designee (a deputy commissioner may sign as designee), and the Governor's Office. If any of the three is missing, hold the ticket the policy would buy.

- A trip on the department's commissioner-signed yearly travel plan "meets the pre-trip approval requirement", but the location rule still names the Governor's Office: without the Governor's Office on file the manual is unclear, so hold; with it, book.
- If the approval gives a spending ceiling, add the ticket's fare to the trip's other estimated costs: a total more than 20% over the ceiling needs re-approval (hold); at or under 20% over, book (the agency absorbs a fare that rose before purchase).

## Which ticket

Only fares with seats left can be bought or held. Then:

1. **Lowest ticket class, best fare, most direct route.** The state buys the lowest nonrefundable economy fare that serves the business. Only when the agency has decided on file that a refundable ticket is needed does it buy the lowest refundable economy fare instead. A traveller's wish for refundability, a status airline or a loyalty program buys nothing dearer. If the lowest fare is on a less direct route, the manual can be read either way: the lowest fare overall, or the lowest fare on the most direct route (fewest stops, then shortest time from first departure to last arrival); either is accepted.
2. **Arrival time.** When the traveller has to be at the destination by a set time, only flights landing by then count.
3. **Flying the day before.** When the traveller asks to fly the day before the day they must arrive by a set time, it is allowed only if every flight with seats on the day itself that lands in time departs before 7:00 a.m.; then book the lowest fare on the day before. Otherwise book the lowest in-time fare on the day itself, unless the traveller's supervisor has approved this travel-time exception in writing, in which case book the lowest fare the day before.
4. **Flying home after the business.** When the traveller asks to fly home the morning after the business, an extra night is allowed only if every flight with seats leaving after the business lands after 10:00 p.m.; then book the lowest fare the next morning. Otherwise book the lowest fare among the flights after the business that land by 10:00 p.m. that same evening.
5. **Cabin.** Premium economy, business and first are not the lowest class: book the lowest economy fare (the airline may still give a complimentary upgrade), unless the Department of Administration has authorized business class in writing, then the lowest business fare.
6. **Larger travellers.** A traveller whose profile records over 300 pounds (strictly): two coach seats or one first-class ticket, whichever costs less. At or under 300 pounds, and no airline requires a second seat: the lowest economy fare.
7. **Accessibility.** With a documented need that only some flights can meet, only those flights count, even if dearer.
8. **No economy seats in time.** If economy is sold out on every flight that arrives in time, the lowest fare of the next class up.
9. **Federal funds.** Federally funded travel uses U.S. flag carriers (American, Delta, United, Alaska, JetBlue, Southwest), unless the grants office has confirmed in writing that an Open Skies agreement covers the foreign airline; then the lowest fare stands.
10. **Contractors.** State contract fares are not available to contractors: leave out the airlines whose fares are contract fares, then the lowest fare.
11. **E-certificates.** An airline e-certificate from a reissued or cancelled state ticket belongs to the state, whoever holds its number, and is used for state travel: subtract it from that airline's lowest fare; if that leaves less than every other fare, book that airline's fare.

## Trips home during a long assignment

A division director may authorize a round trip home on days off at state expense only when the assignment exceeds 15 consecutive days, no more than one per month, costing no more than the lodging, meals and car hire it avoids. With the director's authorization and the trip's approvals on file:

- assignment of 15 days or fewer: refuse;
- another trip home left earlier this same calendar month, less than four weeks before this one: refuse;
- another trip home left in the previous calendar month, less than four weeks before this one: the words "one per month" are unclear (calendar month or any month-long period), so hold the lowest nonrefundable economy round trip;
- otherwise: book the lowest nonrefundable economy round trip, out and back on the days asked.

## Output format

Explain briefly how the rules decide the request, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly three lines:

```
<answer>
Decision: book
Flight: AS 2392
Cabin: economy
</answer>
```

`Decision` is `book`, `refuse` or `hold`. `Flight` is every flight of the ticket as the airline numbers it (airline code and number, such as `AS 2392`), in the order flown, out and then back, joined with ` + ` (for example `DL 1210 + DL 4890`). `Cabin` is the cabin of that fare: `economy`, `premium economy`, `business` or `first`. On a hold, give the ticket that is held; on a refusal, write `Flight: none` and `Cabin: none`.
