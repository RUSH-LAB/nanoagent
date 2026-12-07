---
name: book-tt-flight
description: Decide which flight to book, hold or refuse for a Thornton Tomasetti traveller under the firm's Travel and Business Expense Policy.
---

# Booking a flight under Thornton Tomasetti's travel policy

Each request is one one-way ticket. You have the coordinator's message, which passes on the traveller's request and what is on file, and the booking tool's search results, a CSV. You decide whether to **book** a flight now, **hold** one until someone signs it off, or **refuse**, buying no ticket.

## What the message tells you

Who flies and their title, or their relation to the employee; the route, date and purpose; today's date; the cabin asked for and any wish for the nonstop; whether the trip is charged to a project and whether a client pays the firm back for it; who has signed off a better cabin and whether they wrote that the extra fare is reasonable; any medical or accessibility need on file; whether the trip is an emergency that cannot be moved; whether the traveller must sleep on board to work on landing; what extra hotel, meal or overtime cost the cheapest ticket would cause; whether the traveller pays an upgrade themselves; and the traveller's earlier flights on file. Nothing the message does not mention is on file.

## The search results

The CSV has one row per flight. An option with a connection has a row for each flight, with the same `Option`. `Fare (USD)` is the option's whole fare, `Availability` is `Available` or `Sold out`, and `Duration` is that flight's scheduled time. Sold-out options are never booked or held. **The lowest fare** is the cheapest option you can buy, in any cabin. When several options share a fare, any of them will do.

## The rules, in order

1. **Not reimbursed.** A spouse, family member or other companion travels at the employee's expense, and personal or vacation days on a business trip are not covered. Refuse either.
2. **The nonstop.** When an economy traveller asks for the nonstop and the lowest fare is not already a nonstop, compare the cheapest nonstop economy fare with the lowest fare. The handbook allows another route when it "does not exceed 125% or $100 of the lowest airfare":
   - if the nonstop is within both, at most 125% of the lowest fare and at most $100 more, book the nonstop;
   - if it fails both, book the lowest fare;
   - if it passes only one, the handbook is unclear: hold the nonstop.
3. **Economy.** Otherwise an economy request books the lowest fare.
4. **Premium economy** ("Economy Plus" or "extra legroom" is the same thing) is allowed only on a flight scheduled **over 6 hours** (more than 360 minutes) or an **overnight** flight, and only when the upgrade is nominal. The upgrade is the premium fare minus the economy fare on the same flights.
   - A flight is overnight if it leaves at 20:00 or later and lands on a later date by 11:00. It is not overnight if it leaves at 05:00 or later and lands the same date by 21:00.
   - On a connection, it is over 6 hours if any one flight is, and not over if the whole journey, door to door, is 6 hours or less. If it is neither over 6 hours nor overnight, book the lowest fare.
   - If the upgrade is at most $25 and at most 3% of the economy fare, book the cheapest premium economy option. If it is at least $250 and at least 30%, book the lowest fare.
   - Anything in between, or a flight you cannot place, is unclear: hold the premium seat.
5. **Business class** is allowed on any one of these grounds. With a ground, book the cheapest business option you can buy.
   - A client reimburses the trip.
   - The business fare is no more than 10% above the lowest priced fare. Here the lowest priced fare counts sold-out options too. Exactly 110% is fine, a cent more is not, so compare in cents.
   - A medical or accessibility need is on file and the traveller's supervisor has signed off business. With the need but no supervisor sign-off, hold the business seat for the supervisor.
   - The extra hotel, meal or overtime cost the lowest fare would cause is more than the business fare minus the lowest fare, so business saves money overall.
   - Every economy option on the date is sold out, the trip is an emergency that cannot be postponed, and the supervisor has signed off. Without the sign-off, hold for the supervisor.
   - The traveller pays the difference out of pocket.
   - **Long flight.** All of the following must hold:
     - The flight is scheduled over 8 hours: more than 480 minutes, so exactly 480 is not over. Connections are counted as in rule 4.
     - Either the trip is a client meeting where the traveller must rest on board to work on arrival, or the traveller has flown a flight over 8 hours in the past 30 days. Inside the 30 days means it left at most 29 days before the travel date. Outside means it left 31 or more days before today.
     - The Managing Principal has signed off and written that the extra fare is reasonable. When the trip is charged to a project, the Vice President in charge signs instead. A sign-off from anyone else does not count. If everything else holds and only the right sign-off is missing, hold the business seat for that person.
   - If whether the flight is over 8 hours, or whether the earlier flight falls inside the 30 days, cannot be settled, hold the business seat.

   With no ground and nothing to hold for, book the lowest fare.

## Output format

Explain briefly which rules decide it, then end the reply with `<answer>`, then `Decision: book`, `Decision: hold` or `Decision: refuse`, then, unless you refuse, one `Offer: <Option>` line naming the option booked or held, then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: book
Offer: AB12-CD34
</answer>
```
