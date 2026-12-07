---
name: book-vumc-flight
description: Decide whether to book, hold or refuse one Vanderbilt University Medical Center traveller's flight under VUMC's travel policy (FIN 4.7), from the request and the booking tool's search export.
---

# Booking a VUMC flight

You decide one one-way flight ticket for a VUMC employee's trip under FIN 4.7, VUMC's travel policy: buy it now (**BOOK**), hold it and buy nothing yet (**HOLD**), or buy nothing (**REFUSE**). Use only what the request tells you (who flies, from where to where, when and why, by when they must land, what pays, what they ask for, the sign-offs on file) and the search export.

## Reading the search export

VUMC's online booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare: airline, cabin, fare in US dollars, fare type and availability repeat on each of its rows. `Departs` and `Arrives` are local times at each airport; `Duration` is that flight's scheduled time in the air (time on the ground between flights is not in it).

- An option that is **Sold out** never counts.
- When the traveller has to be somewhere by a set time (a 10 a.m. workshop the morning after), an option that lands later does not meet the business need and never counts.
- Compare fares exactly, to the cent. When the fare a rule picks is shared by several options, every one of them is right: name them all.

## 1. Tickets VUMC never buys

- A spouse's, partner's or other companion's ticket: REFUSE.
- A personal leg (a vacation before or after the business trip): REFUSE.

## 2. The fare

- **The lowest available economy fare** that meets the business needs. An airline asked for to earn rewards does not change that; a traveller may upgrade at their own expense or with their own points, and VUMC still buys the economy fare.
- **International** flights must be bought through the booking tool or VUMC's travel agency: a cheaper fare on an airline's own website is not an option, and saving money is not a business need that excuses it.
- **A private or corporate aircraft** needs written advance approval from Risk and Insurance Management and the CFO; without both, book the commercial fare.
- **Federally funded foreign travel** (Fly America): only U.S. airlines (American, Delta, United, Alaska, JetBlue, Southwest) may be used: book the lowest U.S.-airline economy fare, even when a foreign airline is cheaper. The Open Skies exception never applies to travel reimbursed by the **Department of State** or the **Department of Defense**.

## 3. Business or first class

Business or first class needs **both** the traveller's officer's written approval given in advance **and** one of these conditions on the flights booked:

- **any** flight is scheduled at **more than four hours** in the air (exactly 4h 00m is not more), or
- the flights together are scheduled at **more than seven hours** in the air, or
- a medical justification documented and approved by Equal Opportunity, Affirmative Action and Disability Services (EAD).

With both, book the cheapest seat in the cabin asked for among the options that meet a condition. Without the officer's approval, book the lowest economy fare, however long the flight. An officer's approval given only on condition that the trip meets the policy, with no condition met, also gets the lowest economy fare.

- An exception to the policy approved in writing by both the COO and the CFO: book the cheapest seat in the cabin asked for.
- A paying award whose own terms limit air travel to economy supersedes the policy: the lowest economy fare.
- **Premium economy**: the policy reimburses economy upgrades (Economy Plus, exit row) but does not say whether a premium economy fare is one: HOLD both the cheapest premium economy fare and the lowest economy fare.

## 4. The trip approval

The traveller's supervisor must approve the trip before VUMC funds are committed. If that approval is not on file yet, **HOLD** the fare the rules above pick instead of booking it.

## Output format

Explain briefly which rule decides it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then one `Offer: <Option>` line for each option booked or held (none for a refusal, two when you hold two options, in either order), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
