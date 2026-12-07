---
name: audit-un-travel
description: Audit a proposed UN official trip under our reading of ST/AI/2013/3/Rev.1, finding the cabin the traveller is entitled to and every rule the trip breaks.
---

# Auditing a UN official trip

A certifying officer gives you a travel request: who travels (their category), why, from where to where and on which date, when the request was submitted, when the ticket is or was issued, and the proposed flights and cabin. They attach the booking tool's search for that date. Find the cabin the traveller is entitled to, list every rule the trip breaks, and say whether it complies. Travellers often argue their case; check their numbers rather than taking them.

## The booking tool's export

One row per flight of an option, with the flight's local departure and arrival times and its `Duration` in the air. The same flights are offered once per cabin, each its own option with its fare, so a route (one sequence of flights) has an economy fare and a business fare. All the routes leave on the same date and join the same two cities. Times are local to each airport:

- A connection's layover is the time from the arrival to the next departure at the connecting airport; both are that airport's local time.
- A route's elapsed time is its flights' durations plus its layovers. Never subtract a departure from an arrival in different cities: they are in different time zones.
- Dates count in calendar days: from March 3 to March 20 is 17 days.

## The entitled cabin

Economy, unless a rule below gives business.

- Consultants and training participants: always economy.
- Staff below Assistant Secretary-General level (any G, P or D grade) travelling for learning and development, that is attending a training: always economy.
- An instructor (even on learning and development travel, since they teach it) and staff below ASG on official business get business if the **proposed** route meets either duration rule, otherwise economy.
- Assistant Secretaries-General and above are out of scope.

Duration rules:

- **Single flight:** a flight of 9 hours (540 minutes) or more in the air. 539 minutes doesn't qualify.
- **Combined time:** for one journey part, add the in-air minutes of its flights and, for each connection inside the part, its layover but at most 2 hours (the lesser of the layover and 120 minutes). 11 hours (660 minutes) or more qualifies; 659 doesn't. Time before the first flight or after the last never counts.
- **Stopovers:** a layover of more than 12 hours splits the journey into separate parts, which are never added together. A layover of exactly 12 hours keeps one part and counts as 2 hours.

The entitlement comes from the proposed route only, whatever cabin was proposed and whether the route is allowed.

## The route

- The most direct route is the candidate with the least elapsed time.
- A route passes the **time rule** if its elapsed time is less than 4 hours (240 minutes) longer than the most direct route's. Exactly 4 hours longer fails.
- A route passes the **cost rule** if its fare in the entitled cabin is no higher than the lowest fare in the entitled cabin among the routes that pass the time rule. Compare entitled-cabin fares even when a lower cabin was proposed. A cheaper route that fails the time rule never counts.

## The violations

- **cabin above entitlement:** business proposed, economy entitled. Proposing economy when business is entitled is a voluntary downgrade and never a violation.
- **route exceeds time limit:** the proposed route fails the time rule.
- **route not least costly:** the proposed route fails the cost rule. Both route violations can apply at once.
- **late arrangement:** the ticket is issued fewer than 16 calendar days before departure. Exactly 16 days is on time.
- **late request above economy:** business proposed and the request submitted fewer than 21 calendar days before departure. Exactly 21 days is on time. A late request never lowers the entitlement, and with economy proposed it is no violation.

The trip complies exactly when there's no violation.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own: `Entitled cabin: economy` or `Entitled cabin: business`; then one line `Violation: <name>` per violation, with the names exactly as above, in the order listed above; then `Compliant: yes` or `Compliant: no`. For example:

```
<answer>
Entitled cabin: business
Violation: route exceeds time limit
Violation: late arrangement
Compliant: no
</answer>
```
