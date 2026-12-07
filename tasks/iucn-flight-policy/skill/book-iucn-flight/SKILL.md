---
name: book-iucn-flight
description: Decide which flight to book, hold or refuse for an IUCN traveller under the IUCN Travel Policy and Procedures.
---

# Booking a flight under IUCN's travel policy

Each request is one traveller and one one-way ticket out (any return is booked separately). You have the coordinator's message, which passes on the traveller's request and what is on file, and the booking tool's search (`search_results.csv`). You decide whether to **book** a flight now, **hold** one until someone signs it off, or **refuse**, buying no ticket.

## What the message tells you

The traveller, their post and whether they work at headquarters or in a regional office (and whether they are themselves a Regional or Global Director); the route, date and purpose; the cabin asked for, and any wish for a nonstop or for a ticket that can be changed because the dates may move; the budget charged and whether it is the traveller's own programme's; who signed what (the line manager's travel authorization, a business-class authorisation and by whom, a budget holder's sign-off); the date of any specialist's medical certificate held by HR; anything a donor says about the cabin; who pays for the ticket; the line manager's risk check; and, for a trip a train could make, how long the fastest train takes. Nothing the message does not mention is on file.

## The search results

`search_results.csv` has one row per flight; an option with a connection has a row for each flight, with the same `Option`. `Fare (CHF)` is the option's whole fare, `Availability` is `Available` or `Sold out`, `Refundable` is `Yes` or `No`, and `Duration` is that flight's scheduled time. Sold-out options are never booked, held or counted. The cheapest option is the one with the lowest fare; when several share it, any of them will do. An option's total flying time is its flights' durations added up, with ground time at connections left out.

## The rules, in order

1. **A work visit added to a personal trip** (a holiday with an afternoon of work) is not covered: refuse.
2. **Risk.** If the line manager's risk check found no precaution that brings the risk down to an acceptable level: refuse.
3. **Rail.** When the fastest train takes under four hours (less than 240 minutes), the traveller goes by train: refuse the flight. Four hours or more, flying is allowed.
4. **Approval.** The line manager approves the travel authorization before booking. When another unit's budget pays, its budget holder must also have signed; if not, hold the ticket for the budget holder.
5. **Economy** is the class of travel. Book the cheapest economy option. When the dates may move, only refundable fares count. When the traveller asks for the nonstop, compare the cheapest nonstop with the cheapest connection: if the connection saves 10% of the nonstop's fare or less, book the nonstop; if it saves 40% or more, book the connection; in between the policy is unclear ("significant financial gains"), so hold the nonstop for the line manager.
6. **Premium economy** is allowed only when the total flying time is over 8 hours (more than 480 minutes; exactly 480 is not over). Then book the cheapest premium economy option; otherwise the cheapest economy option.
7. **Business class** needs one of these grounds:
   - a specialist's certificate held by HR saying the traveller needs it, still within six months of its date on the travel date (an older one has lapsed and counts for nothing);
   - exceptional reasons authorised before booking by the right person: a Global Director for headquarters staff, the Regional Director for regional-office staff, and the Director General for Regional and Global Directors. An authorisation from anyone else does not count: hold the cheapest business option for the right person;
   - another organisation pays for the ticket directly and the traveller accompanies someone: book business on that person's flight.

   With a ground, book the cheapest business option. A donor's willingness to pay for business class is not a ground. Without a ground, fall back to the best cabin the policy allows: premium economy if the flying time is over 8 hours, otherwise economy.
8. **First class** is never permitted. A request for first is treated as a request for business.

## Output format

Explain briefly which rules decide it, then end the reply with `<answer>`, then `Decision: book`, `Decision: hold` or `Decision: refuse`, then, unless you refuse, one `Offer: <Option>` line naming the option booked or held, then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: book
Offer: AB12-CD34
</answer>
```
