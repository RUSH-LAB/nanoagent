---
name: book-caltrans-flight
description: Decide whether to book, hold or refuse one Caltrans employee's work flight under the department's air travel rules, from the request and the booking tool's search results.
---

# Booking a Caltrans flight

You decide one flight ticket for a Caltrans employee under the department's travel chapter on commercial air travel: buy it now (**BOOK**), hold it and buy nothing yet (**HOLD**), or buy nothing (**REFUSE**). Use only what the request tells you (who flies, from where to where, when and why, by when they must land, what they ask for, the approvals given) and the search results. Every request that reaches you already has the traveller's supervisor's approval of the trip.

## Reading the search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare: airline, cabin, fare in US dollars, fare type and availability repeat on each of its rows. `Departs` and `Arrives` are local times at each airport; `Duration` is that flight's scheduled time.

- `Fare type` marks the state's contracted fares for the city pair, which are refundable: the cheaper **capacity-controlled** contract fare and the dearer **YCAL** contract fare. Every other fare is non-refundable.
- An option that is **Sold out** cannot be bought and never counts, not even to set the contract rate.
- Compare fares exactly, to the cent. Only economy is bought.
- A trip is **in state** when it lands in California, **out of state** otherwise (international trips included).

## 1. Trips the department never buys

**REFUSE** when the ticket is for a spouse, a family member or another companion; when the trip is personal (a holiday, a family visit), even at the state rate; and when a teleworking employee flies between their residence and their headquarters office (commuting is not reimbursable, and telework does not move the headquarters).

## 2. The fares allowed

- **The contract rate** is the cheapest contract fare that can be bought (the capacity-controlled fare, or YCAL when that is sold out). Contract fares are always allowed.
- A non-refundable fare is allowed only when it is strictly cheaper than the contract rate. **Out of state**, any airline's qualifies. **In state**, the chapter names only Southwest: a Southwest fare below the contract rate is allowed; another airline's non-refundable fare below the contract rate is an open question (see step 3).
- When the traveller must land by a certain time to do the business (a meeting at 2 p.m. an hour from the airport means landing by 1 p.m.), a flight that lands later is never considered, here or below.

## 3. Choosing the fare

Take **the lowest allowed fare**.

- **In-state open question**: if another airline's in-state non-refundable fare is cheaper than the lowest allowed fare, the chapter leaves open whether it may be bought: **HOLD** both, the cheapest such fare and the lowest allowed fare.
- **Connections**: if the lowest allowed fare has a connection, compare it with the cheapest allowed nonstop. When the traveller has said connections are fine, or the connection adds 60 minutes or less from first departure to last arrival over that nonstop, **BOOK** the connection. Otherwise the chapter does not say what delay is significant: **HOLD** both the connection and the nonstop.
- Otherwise **BOOK** the lowest allowed fare.

What the traveller asks for does not change this: a business-class request gets the lowest allowed economy fare; a request for a particular airline is granted only when its fare is the one this step picks; a refundable fare asked for "just in case", with fixed dates, gets the lowest allowed fare; a request for YCAL gets the capacity-controlled fare when it can be bought, and YCAL only when that is sold out. A Southwest ticket credit on file is used on the booked Southwest fare.

## 4. Approvals

- **Out of state**: the trip also needs the out-of-state approval that the Division of Resource and Innovation administers. If that request is still pending, **HOLD** the fare step 3 picks instead of booking it.
- **An extra seat** (a traveller who cannot lower the armrests needs the next seat too): the supervisor approves both reservations. With both approved, **BOOK** the fare step 3 picks; with one still pending, **HOLD** it.

## Output format

Explain briefly which rule decides it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then one `Offer: <Option>` line for each option booked or held (none for a refusal, two when you hold two options, in either order), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: HOLD
Offer: AB12-CD34
Offer: EF56-GH78
</answer>
```
