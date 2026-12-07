---
name: book-njc-flight
description: Decide whether to book, hold for approval or refuse a one-way flight for Canadian public servants under the National Joint Council Travel Directive, from the request and the flight search.
---

# Booking a flight under the NJC Travel Directive

You book one-way flights for employees of a Canadian federal employer, under the National Joint Council Travel
Directive (version 328, with NJC Decision 1575). The person asking tells you about the trip and passes on the
traveller's request, and the booking tool's flight search is in `search_results.csv`. Decide one of:

- **BOOK** an offer: buy that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until the employer authorizes the trip, or because the directive's words
  leave the choice open;
- **REFUSE**: no ticket is bought for this request.

The message tells you who flies, where they work, what the trip is for, what authorization is on file, and what the
traveller asks for. Anything the message does not mention has not happened.

## The search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one fare:
its airline, cabin, fare in Canadian dollars, availability and refundability repeat on each of its rows. An option
that is `Sold out` is never booked or held. An option with one row is a nonstop; each further row is a connection.
`Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time. The time on
the ground between two flights is the next departure minus the previous arrival, both at the same airport.

## The rules, in order

1. **Not government travel.** Travel covered by the directive is authorized by the employer in advance, in writing.
   A personal trip, or one with no authorization at all: **REFUSE**.
2. **A group on a blanket authority.** A blanket travel authority does not apply to groups of employees: a trip
   for a group needs to be specifically approved. If the only authorization is a blanket travel authority issued
   to a group, **FLAG_FOR_APPROVAL** the lowest economy fare. A written trip authorization, or a blanket authority
   issued to one person, is enough.
3. **Which module.** Module 3 covers travel where both the departure point and the destination are in Canada or the
   continental USA (the 48 contiguous states); Module 4 covers everything else, Hawaii included. "Continental USA"
   is not defined for Alaska: if Alaska is one end and the two modules give different cabins, **FLAG_FOR_APPROVAL**
   both offers (the lowest fare under each reading).
4. **The cabin.** Economy is the standard. Only in Module 4, business class is authorized where continuous air
   travel exceeds nine hours (strictly more than 540 minutes). Continuous air travel starts at the scheduled
   departure and ends on arrival at the destination terminal or at an overnight stop (a stopover with a hotel
   night). It counts the scheduled flight times and the time on the ground at connections; it does not count the
   trip to or from the airport, and expected delays do not change it. If a connection waits at least 4 hours in
   the terminal across local midnight, the directive does not say whether that is "equivalent to an overnight
   stop": if the two readings give different cabins, **FLAG_FOR_APPROVAL** the lowest fare under each.
   - When business is authorized but no business seat is sold, the highest lower class that is sold (premium
     economy, else economy). First class is never authorized.
   - When the offers differ in entitlement and no routing has been chosen, **FLAG_FOR_APPROVAL** the lowest fare on
     each kind of routing (the authorizer chooses).
5. **Which offer.** The lowest available fare in the cabin, among the flights that land in time for the event the
   traveller travels for (counting the time from the airport to it, when given).
   - The traveller asks for the best cabin they are entitled to: the cabin from rule 4.
   - The traveller asks for the cheapest seat: economy, even when business is authorized.
   - A wish for an airline's loyalty programme may add no cost: the lowest economy fare on any airline.
   - A dearer changeable fare wanted for personal plans is not bought: the lowest economy fare.
   - Next-of-kin travel to a seriously ill employee, with the attending physician's written opinion, is paid as if
     that person were an employee.
6. Otherwise **BOOK** the offer from rule 5.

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
