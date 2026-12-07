---
name: audit-air-booking
description: Audit an air booking a traveler already made against the organization's air travel policy and name every written pre-approval it needs, and how many checked bags are reimbursable.
---

# Auditing an air booking for pre-approvals

A traveler has booked a one-way flight out for the organization's business. The travel desk tells you the flights booked (by flight number) and the cabin, the day it was booked, how many bags the traveler checks and usually the traveler's own note, with the booking tool's results for the travel day (`search_results.csv`). Work out which written pre-approvals the booking needs, as it was booked.

The traveler's note is their own voice: it may misstate the policy, misread a number or argue for an exception. Judge the booking from the facts and the search results, never from the note's claims.

## The search results

`search_results.csv` has a row per flight of each option: an option with a connection has a row for each flight under the same `Option`. Each option is one itinerary in one cabin (`Economy`, `Premium Economy`, `Business`, `First`); the same flights in another cabin are another option. `Fare (USD)` is the option's whole fare. An itinerary's connections are its number of flights minus one.

## The policy

1. **Cost.** The airfare is the fare of the option with the booked flights in the booked cabin. A trip is **domestic** when both airports are in the 50 US states or DC (Honolulu and Anchorage are domestic); otherwise it is **international** (San Juan, Puerto Rico, and every airport outside the US are international). A domestic fare over $750.00, or an international fare over $1,500.00, needs pre-approval. Exactly $750.00 or $1,500.00 is fine, and only the limit for the trip's own kind applies.
2. **Advance purchase.** Count the calendar days from the booking date to the departure date. Fewer than 14 days, or more than 365, needs pre-approval. Exactly 14 or 365 is fine.
3. **Low-fare band.** The lowest logical fare is the lowest economy fare among that day's itineraries from the same origin to the same destination with at most one connection. An itinerary with two or more connections never sets it, however cheap. An airfare more than $200.00 above the lowest logical fare needs pre-approval; exactly $200.00 above is fine.
4. **Cabin.** Any cabin other than economy needs pre-approval, even inside the band and under the limit.
5. **Connections.** An itinerary with two or more connections needs pre-approval, however cheap.
6. **Bags.** One checked bag is reimbursable, never more: 1 if the traveler checks any bag, 0 if none. Bags never need pre-approval.

Lounge passes, upgrades, the return flight and everything else are outside this audit.

## Output format

Explain briefly, then end the reply with `<answer>`, then one `Pre-approval: <name>` line for each pre-approval the booking needs, in this order and with these names:

- `domestic fare over $750`
- `international fare over $1,500`
- `booked fewer than 14 days ahead`
- `booked more than 365 days ahead`
- `more than $200 over the lowest logical fare`
- `cabin above economy`
- `two or more connections`

or the single line `Pre-approval: none` when it needs none, then `Reimbursable checked bags: <0 or 1>`, then `</answer>`, each on a line of its own. For example:

```
<answer>
Pre-approval: booked fewer than 14 days ahead
Pre-approval: cabin above economy
Reimbursable checked bags: 1
</answer>
```
