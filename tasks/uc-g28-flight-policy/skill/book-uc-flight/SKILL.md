---
name: book-uc-flight
description: Decide whether to book, hold or refuse one University of California flight under the UC travel regulations (G-28), from the request and the search export.
---

# Booking a University of California flight

You decide one one-way flight ticket for a University of California trip under G-28, the UC travel regulations: buy it now (**BOOK**), hold it and buy nothing yet (**HOLD**), or buy nothing (**REFUSE**). Use only what the request tells you (who flies, from where to where, when and why, which account pays, what they ask for, what is on file) and the search export. The traveller is a University employee unless the request says otherwise.

## Reading the search export

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare: airline, cabin, fare in US dollars, fare type and availability repeat on each of its rows. `Departs` and `Arrives` are local times at each airport; `Duration` is that flight's scheduled time.

- An option that is **Sold out** never counts.
- Compare fares exactly, to the cent. When the fare a rule picks is shared by several options, every one of them is right: name them all.
- **Travel time** is from the first departure to the last arrival, connections included; mind the time zones (adding the flights' durations and the time on the ground gives it).

## 1. Trips the University never buys

- Work within the scope of the UC/DOE contract for Lawrence Berkeley National Laboratory: G-28 does not apply. REFUSE.
- A **personal** trip, even one the traveller offers to pay back: REFUSE.
- A dependent's ticket charged to a **federal** award: REFUSE, whatever pre-approval is on file.
- A job candidate gets one round-trip coach fare per round of interviews, approved in advance by the inviting department; a second ticket in the same round: REFUSE.

## 2. The fare

- **Coach** applies to all travel, regardless of purpose, fund source or flight length: the cheapest economy fare.
- **Unused ticket**: a nonrefundable ticket from a canceled University trip must be used on the traveller's next business trip. Book the cheapest economy fare on the airline that issued it, even when another airline is cheaper.
- **Federal funds (Fly America)**: when a federal award (NIH, NSF, ...) pays the airfare, only U.S. airlines (American, Delta, United, Alaska, JetBlue, Southwest) may be used. If a U.S. airline flies the route nonstop, book the cheapest U.S. nonstop. Otherwise book the cheapest U.S.-airline fare, unless, against the foreign airline's itinerary leaving at the same time, the U.S. airline would extend travel time by **6 hours or more** (6:00 exactly counts): then the foreign airline may be used, and the cheapest fare of all is booked.
- **The award's own terms**: when they are stricter than G-28 they govern (economy); looser terms (business on long flights, say) do not. A union contract's terms on flights govern where they differ from G-28.
- **Economy Plus** and other dearer economy fares: book it when the campus's local travel policy on file reimburses it; with no local policy on file, HOLD it.

## 3. Business or first class

A business request is granted only in one of these circumstances; otherwise book coach as in section 2, however long the flight or close the price.

- **Coach costs more** than business on the same flights: book the cheapest business fare.
- **Only business is offered**: when the route has no coach service at all, book the cheapest business fare. When coach is sold on the route but sold out on that date, whether business is then "the only service offered" is unclear: HOLD the cheapest business fare.
- **Overnight travel without a chance of normal rest** before work starts, with the agenda and the host's note that no other start date or time was open in the campus file. It clearly applies when the flight leaves at 9 pm local or later, lands on the next local date by 8 am, and the engagement starts that same morning: book the cheapest business fare. It clearly does not when the engagement starts on a later date than the landing (landing by 10 pm): coach. Anything in between: HOLD the cheapest business fare.
- A **documented medical need** (a doctor's note on file): book the cheapest business fare.
- The **Chancellor's written authorization**, given in advance, or a written authorization from someone the Chancellor has delegated that authority to **in writing**: book the cheapest business fare. No one may approve their own travel: a traveller who signed their own business authorization gets coach. A sign-off from anyone else who holds no written delegation from the Chancellor is not enough yet: HOLD the cheapest business fare for the Chancellor's approval.

## Output format

Explain briefly which rule decides it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then one `Offer: <Option>` line for each option booked or held (none for a refusal), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
