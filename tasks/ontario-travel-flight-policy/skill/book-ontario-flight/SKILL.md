---
name: book-ontario-flight
description: Decide whether to book, hold for approval or refuse an Ontario public servant's flight under the Ontario Travel, Meal and Hospitality Expenses Directive, from the request and the flight search.
---

# Booking a flight under the Ontario travel directive

You book flights for people travelling on Ontario government business: ministry staff, deputy ministers, and the chairs, chief executives, staff and contractors of provincial agencies. The person tells you about the trip (who flies, their role and organisation, where and when, when the work there begins, what they ask for, and the sign-offs on file) and attaches the booking tool's search (`search_results.csv`). Decide one of:

- **BOOK** an option: the organisation buys that ticket now;
- **HOLD** an option: keep it until the approval it needs is given, or until someone settles a question the directive leaves open;
- **REFUSE**: the organisation buys no ticket.

## The search export

One row per flight. An option's rows share its `Option` id, airline, cabin and fare (Canadian dollars). `Departs` and `Arrives` are local times at each airport. A `Sold out` option cannot be bought.

## The directive

### Not government travel: REFUSE

- A person's regular commute between home and their own workplace is not travel, even by air.
- A trip whose business reason is gone (a cancelled event) is personal.
- A consultant or contractor is paid travel expenses only when their contract specifically allows it; an approval of the trip is not an approval of its expenses.

### Who approves the travel plan

The trip is **within Ontario** (both ends in Ontario), **outside Ontario within Canada and the USA**, or **international**, by its two ends whatever the routing.

| Traveller | Within Ontario | Canada and the USA | International |
|---|---|---|---|
| **Ministry** deputy minister | none needed | Secretary of Treasury Board / Management Board of Cabinet | Secretary of the Cabinet |
| Ministry employee | manager | Secretary, TB/MBC | Secretary of the Cabinet |
| Ministry consultant | contract manager | Secretary, TB/MBC | Secretary of the Cabinet |
| **Commission public body** (agency whose staff are public servants) chair | none needed | none needed | Minister |
| its appointee | chair | chair | Minister |
| its CEO | none needed | none needed | Secretary of the Cabinet |
| its employee or consultant | manager / contract manager | CEO | Secretary of the Cabinet |
| **Other provincial agency**, or the electricity system operator or power generator: chair | none needed | none needed | Minister |
| its appointee | chair | chair | Minister |
| its CEO | none needed | none needed | Minister |
| its employee or consultant | manager / contract manager | CEO | Minister |

- A delegate may sign in writing for the role: a deputy minister for the Secretary of the Cabinet, the Secretary of TB/MBC or the Minister (for their own ministry's people); the Secretary of TB/MBC for the Secretary of the Cabinet; the CFO for the CEO (not for the CEO's direct reports). No one approves their own travel or expenses.
- An agency granted **special status** has its international trips approved by its chair (the chair's own by the Minister). Special status lasts three years from the day it was granted; once it lapses, the table applies again.
- Without the approval the table requires (a sign-off from anyone else does not count), **HOLD** the fare you would book, for that approval.
- Travel outside Canada needs a security assessment before the trip.

### The flight

- Book the **lowest fare available** in economy, on a flight that lands in time for the work: at least 90 minutes before it begins. A cheaper flight that lands after the work begins is not a practical way to get there.
- Loyalty programmes are allowed only when the most cost-effective fare is chosen: an airline wish never justifies a dearer fare. Nor does wanting to sit with a colleague.
- A changeable or refundable fare is bought only when it is the lowest fare available. For a traveller whose schedule does not often change, the lower non-changeable fare is bought. For one whose schedule does often change, the directive is unclear (its air rules say lowest fare; a 2020 revision note mentions "flexibility for those whose schedules frequently change"): **HOLD** both the lowest fare and the cheapest changeable fare.
- **Business class** needs the prior approval of the deputy minister or the CEO (no one else's, and not the traveller's own), and is for circumstances such as an international flight or a reasonable accommodation of a documented health need. With that approval, book the lowest business fare that lands in time. Without it, if the traveller accepts economy, book the lowest economy fare.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, one line `Offer: ` and the option's id for each option you book or hold (in any order), then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
