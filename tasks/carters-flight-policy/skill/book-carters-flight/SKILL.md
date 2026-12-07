---
name: book-carters-flight
description: Decide whether to book, hold for approval or refuse one flight for a Carter's traveller under its travel policy, from the request and the booking tool's search results.
---

# Booking a flight under Carter's travel policy

You decide one flight ticket under The William Carter Company's Travel and Entertainment Policy (revised 10/2014): buy it now (**BOOK**), hold it until someone approves or decides (**HOLD**), or buy nothing (**REFUSE**). Use only what the request tells you (who flies, where, when and why, what they ask for, any sign-offs given, colleagues already ticketed) and the search results. Every request that reaches you already has the traveller's manager's OK for the trip itself.

## Reading the search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one fare: its airline, cabin, fare in US dollars, availability and refundability repeat on each of its rows. `Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time.

- The company buys one ticket: the one-way fare out. The return is booked separately and is not part of this decision.
- Compare fares exactly, to the cent.
- An option that is **Sold out** cannot be bought: it never counts, not as the lowest fare nor anywhere else.
- An option's **travel time** runs from its first departure to its last arrival: its flights' durations plus the time on the ground between them.
- A request may come in less than the 14 days ahead the policy asks for; it is still booked.

## 1. Not company travel

A child taken along on a business trip, or a spouse or partner whose trip is personal: **REFUSE**. Those expenses are personal and the company buys no ticket.

## 2. Who may share an aircraft

Before choosing, drop every option with a flight the traveller may not board, counting the traveller and the colleagues already ticketed on that flight:

- the Chairman and CEO, the President and the CFO may not all three travel aboard the same aircraft;
- no more than 3 board members, no more than 3 executive officers, and no more than 5 vice presidents or above from the same department aboard the same aircraft.

The rules below choose among the options left.

## 3. Economy requests: the lowest logical airfare

The company buys the lowest logical airfare: the cheapest non-refundable economy option. Then:

- **Alternate airports.** When the traveller names other airports near where they are going (within 60 road miles), compare the cheapest option to the destination airport with the cheapest to the alternates. If the alternate is more than $200 cheaper, it must be used: **BOOK** it. If it is cheaper by $200 or less, it is not required: **BOOK** either one.
- **A nonstop wish.** When the traveller wants a nonstop and the lowest fare is a connection (no more than one connection): if the connection adds no more than 2 hours of travel time over the cheapest nonstop and saves $200 or more, it must be chosen: **BOOK** the connection. If it saves less than $200, the traveller may decline the connection: **BOOK** the cheapest nonstop. If it adds more than 2 hours but saves $200 or more, **BOOK** either one.
- **An arrival time.** When the traveller gives the time they need to arrive and the lowest fare lands more than 2 hours from it, a higher fare is acceptable: **BOOK** the cheapest option landing within 2 hours of that time. Otherwise **BOOK** the lowest fare.
- **An airline wanted for miles or status.** Frequent flier benefits must never influence the choice: **BOOK** the lowest fare.
- **A refundable ticket.** It needs the advance approval of both the traveller's supervisor and the T&E Manager. With both: **BOOK** the cheapest refundable economy option. With only one: **HOLD** it for the other.
- Otherwise: **BOOK** the lowest fare.

## 4. Business requests

- Travel within North America (the United States, Canada and Mexico) is economy: **BOOK** the lowest fare.
- International travel is economy for flight times less than 8 hours: **BOOK** the lowest fare.
- Business is acceptable for international flights over 8 hours (every flight of the option longer than 8 hours): **BOOK** the cheapest non-refundable business option.
- A flight of exactly 8 hours is neither less than 8 hours nor over 8 hours, and the policy leaves it open: **HOLD** the cheapest non-refundable business option for a decision.

## 5. Conferences and outside training

Industry conferences and external training events must be approved in advance by the SVP of Human Resources and Talent Development. Without that approval (the manager's OK for the trip is not it): **HOLD** the ticket the rules above choose. With it: **BOOK** that ticket.

## Output format

Explain briefly which rules decide it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, one `Offer: <Option>` line naming the option booked or held (when the rules allow several, name any one of them), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
