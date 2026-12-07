---
name: book-georgia-flight
description: Decide which flight to buy for a State of Georgia employee under the Statewide Travel Policy (updated 02/01/2022) from the booking tool's search results, or whether to hold or refuse it.
---

# Book a flight under the Georgia Statewide Travel Policy

The request comes from the traveller or a colleague: who flies, where and when, why, who pays, what they ask for, and the approvals on file. The booking tool's export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Cabin`, `Fare (USD)`, `Availability` (`Sold out` cannot be bought), `Refundable`, `Flight`, `From`, `Departs`, `To`, `Arrives` (local times) and `Duration`. An option with two rows is a connection.

## 1. What the state pays for

- A family member or companion travelling with an employee, and personal travel: state-contracted fares are not for them and personal expenses are never reimbursed: **REFUSE**.
- Commuting between home and the traveller's primary workstation is not reimbursable: **REFUSE**.
- Personal days may be added to a round trip only when they add no cost to the state, with the supervisor's written approval before booking. Without the written approval: **HOLD**. If the longer trip costs more, buy the business-only round trip.

## 2. The lowest logical airfare

Buy the lowest priced airfare that meets the approved, most logical itinerary: the cheapest non-refundable economy option with seats, landing in time for the business. Nonrefundable fares are used whenever feasible. A domestic trip rests on the immediate supervisor's approval. A booking with less than 14 days' notice needs a written explanation to the approver, which is not a sign-off to wait for.

Then, for a domestic economy trip:

- **A refundable ticket.** It may be used only when it must be (the date is not yet final), and the difference in the cost of the flight must not exceed $150 (exactly $150 is allowed). When the refundable fare is within $150 both of the same flights' nonrefundable fare and of the lowest fare: **BOOK** it. When it is more than $150 over on both counts: **BOOK** the lowest nonrefundable fare. When it is within $150 of one and over $150 of the other, the policy does not say which fare the difference is against: **HOLD** either the refundable fare or the lowest fare. A refundable fare wanted only to qualify for an upgrade is never allowed.
- **Airline credits.** A credit from a cancelled ticket must be used for the traveller's next trip when the airline serves the destination and the credit is still valid on the travel date: **BOOK** that airline's cheapest fare when, with the credit applied, it costs the state less than the lowest fare. An expired credit has lost its value.
- **A preferred time.** Lower cost flights within two hours before or after the preferred flight time should be chosen, unless the reason is related to the traveller's job.
- **A nonstop wish.** A connection should be chosen over the nonstop when it adds no more than two hours to travel time and saves $200.00 or more (both inclusive; travel time is from the first departure to the last arrival): **BOOK** the connection. Otherwise the nonstop is allowed, and so is the cheaper connection.
- **Loyalty programs.** Choosing an airline to earn points at a higher fare violates the policy: **BOOK** the lowest fare.
- **A disability or medical need.** When only a particular flight can carry the traveller, its higher fare may be paid.

## 3. Class of ticket

- Higher class tickets (business, first, premium or comfort seats) are not reimbursable for domestic flights: **BOOK** the lowest economy fare. Upgrades are at the traveller's own expense after booking.
- Travel to Alaska and Hawaii is the exception, but the policy does not say on what terms: the advance approval it asks for abroad is required only for international travel. Without the agency head's approval: **HOLD** the cheapest business fare. With it: **BOOK** that fare.

## 4. International travel

- It needs advance approval by the agency head or designee (by a higher level authority for an agency head).
- Federally funded trips fly U.S. flag carriers (American, Delta, United, Alaska, JetBlue, Southwest): **BOOK** the cheapest U.S. carrier's economy fare, even when a foreign airline is cheaper.
- Business class needs the same advance approval: with it, **BOOK** the cheapest business fare; without it, **HOLD** that fare. Anything above business is prohibited, even with approval.

## Output format

Explain briefly which rules decide it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, one `Offer: <Option>` line naming the option booked or held (when the rules allow several, name any one of them), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
