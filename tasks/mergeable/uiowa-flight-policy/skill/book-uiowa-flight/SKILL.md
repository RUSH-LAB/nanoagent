---
name: book-uiowa-flight
description: Decide which flight a University of Iowa department books for a traveller under the University's Travel Manual, from the booking tool's search results and the trip's facts.
---

# Book a flight under the University of Iowa Travel Manual

A department's travel coordinator gives you a traveller's request, the trip's facts (who flies, the route and date, where and when the University business is, any personal plans, the cabin asked for and the sign-offs on file) and the booking tool's search results, and asks what to book.

## The search results

CSV, one row per flight: `Option` (the code to book), `Airline`, `Cabin`, `Fare (USD)` (the whole one-way fare), `Availability` (only `Available` can be bought), `Refundable`, and the flight's number, airports and local departure and arrival times. An option with a connection has one row per flight, all with its code.

## The manual's rules

1. **Approval first.** Out-of-state trips must be approved in workflow before the trip, and **no one may approve their own form**: even a dean needs the signature of their superior, usually a Vice-President. If the only approval on file is the traveller's own, hold the fare the rules below pick until the superior approves.
2. **Personal legs.** A ticket to anywhere other than the primary business destination contains a personal leg, and the University does not buy it: the traveller pays it and claims only the business portion afterwards. Refuse it. Personal days spent at the business destination itself are not a personal leg.
3. **Coach.** Only coach airfare is allowable. Upgrades to first, business, Economy Plus or other premium seating are allowed only **if there is no additional cost to the University**: an Economy Plus fare even a dollar above the lowest coach fare is coach. A traveller who upgrades with their own frequent-flier points costs the University nothing, so book the coach ticket.
4. **Business class** is allowed only for documented medical reasons, a contractual agreement (a speaker's contract that provides for it), or advance approval by **the Travel department**. Anyone else's approval of business class (a chair's, a dean's, the traveller's own) is not that: book coach. If the Travel department's approval has been asked for and not given, hold the lowest business fare for it. If the business fare is no dearer than the lowest coach fare and none of the grounds applies, the manual's two sentences disagree: hold either of those fares for the Travel department.
5. **The lowest fare that meets the business needs.** In the cabin allowed, book the cheapest available fare that reasonably meets the business travel needs: a flight that lands after the traveller has to be there does not, however cheap. An airline the traveller prefers is no reason to pay more; the University's Delta discount (2-7%) is already in the fares shown.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` (hold the fare and buy nothing yet) or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's `Option` code, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
