---
name: book-blackbaud-flight
description: Decide whether to book, hold for approval or refuse a Blackbaud traveller's flight under the company's travel policy, from the request and the booking tool's search results.
---

# Booking a flight under Blackbaud's travel policy

You handle one traveller's flight request for Blackbaud's travel desk. Use only what the request tells you and the booking tool's search results. The request tells you who flies (an employee, or a spouse or companion going with one), where they are based and whether they sit on the Executive Leadership Team; where, when and why they fly; what they ask for (the cabin, an airline they want, an upgradeable fare); any medical need on file; approvals already given (who signed and for what: business class, a medical exception, companion travel, the trip); colleagues already ticketed on flights of the same route and date, and whether each is on the leadership team; and any ticket the traveller already holds for this trip. Decide one of:

- **BOOK** an offer: the company buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until someone signs it off, or because the policy's words leave the answer open;
- **REFUSE**: the company buys no ticket for this request.

## Reading the search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare: its airline, cabin, fare in US dollars, availability and refundability repeat on each of its rows. An upgradeable fare (an economy fare the airline lets you move up from later) shows the cabin `Economy (upgradeable)`. `Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time.

- An option that is **Sold out** is never booked or held.
- An option's **elapsed time** runs from its first departure to its last arrival, ground time included (mind the time zones).

## The rules, in order

1. **Personal travel**: the company pays only for travel connected with company business, and personal air travel may not be booked through Concur or on the corporate card. **REFUSE**.
2. **A ticket already held for this trip** (same route and date): double-bookings and back-to-back flights are prohibited, backup tickets included. **REFUSE**.
3. **What can be bought.** Only options with seats, with a nonrefundable fare that is not an upgradeable fare. When the traveller is on the leadership team, no more than three members of the Executive Leadership Team, the traveller included, may be on the same flight: an option with a flight (same flight number and date) that already carries three leadership-team colleagues cannot be bought. A connection counts only with at most one plane change each way, of no more than 2 hours. **The lowest fare** is the cheapest economy option that can be bought; if several share it, any of them.
4. **A spouse or companion** whose travel a Senior Vice President or the CEO authorized in advance, to help entertain clients' spouses: **BOOK** the lowest fare.
5. **Business asked for.**
   - *Domestic* (origin and destination both in the traveller's home country, wherever they are and however long the flight): domestic air is coach class, regardless of flight time, so a business class approval does not matter. The one exception is a medical need on file with a medical exception approved by both the travel department and the Vice President: then **BOOK** the cheapest business option that can be bought. Otherwise **BOOK** the lowest fare.
   - *International*: business is allowed only for international travel exceeding 8 hours, single flight or several combined, with the prior approval of the traveller's Vice-President for business class. Judge the 8 hours on the options, one direction at a time: if the flights' durations added together exceed 8 hours, it is over; if the elapsed time, ground time included, is 8 hours or less, it is not over; in between it depends on whether ground time counts, which the policy does not say.
     - Not over: **BOOK** the lowest fare.
     - In between: the policy leaves it open. **FLAG_FOR_APPROVAL** the cheapest business option that can be bought.
     - Over, with the Vice-President's business class approval given: **BOOK** the cheapest business option that can be bought.
     - Over, without it (another signer is not enough): **FLAG_FOR_APPROVAL** the cheapest business option that can be bought, for the Vice-President.
6. **Economy asked for.**
   - *An upgradeable fare asked for*: upgradeable fares are not allowed to be booked, but international travel exceeding 8 hours "can be booked in an upgradeable fare", and the policy says nothing about which wins. Domestic, or international not over 8 hours (judged as in rule 5): **BOOK** the lowest fare. International over 8 hours: **FLAG_FOR_APPROVAL** the cheapest nonrefundable upgradeable option with seats.
   - Otherwise **BOOK** the lowest fare. An airline the traveller wants for their loyalty programme never matters: a frequent flier programme may not add cost beyond the lowest fare.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's `Option` code, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
