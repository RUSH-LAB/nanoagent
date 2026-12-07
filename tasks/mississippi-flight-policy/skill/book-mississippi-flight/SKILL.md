---
name: book-mississippi-flight
description: Decide which flight to buy for a Mississippi state traveller under DFA's State Travel Policy Rules & Regulations (December 2024), from the agency's search results, or whether to hold or refuse.
---

# Book a flight under Mississippi's State Travel Policy Rules & Regulations

The request comes from the traveller or a travel coordinator: who flies (a state employee, a university employee, a board member, a family member), the agency, where from and to, the date and the time they must land by, why, the class asked for, any routing wish (a nonstop, another airport, another day), any free ticket coupon, and the sign-offs on file or still awaited. The search export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Cabin`, `Fare (USD)`, `Availability` (`Sold out` cannot be bought), `Refundable`, `Direction`, `Flight`, `From`, `Departs`, `To`, `Arrives` (local times) and `Duration` (the flight's scheduled time). An option with several rows is a connection.

Decide one of **BOOK** an option (buy it now), **HOLD** an option (keep it until a sign-off arrives, or because the rules' words leave the answer open), or **REFUSE** (the state buys no ticket).

## 1. Who and what the state pays for

- The rules cover state officers and employees on official state business. A husband, wife or other family member travelling along is not covered: **REFUSE**.
- A board member paid the per diem in lieu of salary is an officer of the state, and the agency's cardless account books such travellers on official state business: book them like an employee.
- A trip whose primary purpose is personal (a vacation with a courtesy call on the side) is not state business: **REFUSE**.
- **Frequent flyer awards.** A bonus earned on state travel shall offset later official travel, and the traveller may under no circumstances keep it for personal use. When a free ticket coupon covers this flight and expires before any other planned state trip, it must be used: **REFUSE** the purchase.

## 2. The lowest logical rate

- Buy the lowest logical rate: the cheapest economy option with seats that lands by the time the business needs the traveller. A cheaper flight that lands later is not logical.
- **The least expensive routing shall be used.** A nonstop wanted "if the state will pay for it" is bought only when it costs no more than the lowest logical fare, or when the agency head specified that routing and an eWaiver for paying above the lowest fare was approved by the State Travel Office (OPTFM) before booking. Otherwise book the lowest logical fare, even when it connects.
- **Local airport.** Travellers use their local airport. Another airport is used only when its fare plus the added mileage, parking and staff time costs the state less than the local airport's lowest fare.
- **A day early for a lower fare.** The state pays the added lodging and meals up to the airfare saved: fly early only when the saving is more than the added cost.
- **Leave days.** Personal leave next to the trip is fine when it is approved and the earlier fare costs the state no more than the business day's lowest fare; otherwise book the business day.

## 3. Business class

Business may be authorized only if at least one flight segment **exceeds 6 hours** (more than 360 minutes, one segment at a time), and is not reimbursable unless an eWaiver, signed by the agency head, is approved by the State Travel Office before the trip. University employees do not submit eWaivers: their university's own waiver procedure approves it.

- Waiver approved: **BOOK** the cheapest business option with a segment over 6 hours (a cheaper business option without one cannot be authorized).
- eWaiver signed and still awaiting approval, and some business option has a segment over 6 hours: **HOLD** the cheapest such business option for the State Travel Office.
- No segment exceeds 6 hours: business cannot be authorized on this trip; book the lowest logical economy fare.
- The longest segment exactly 360 minutes with the eWaiver pending: the rule says "exceeds 6 hours" but the eWaiver form says "six hours or longer". **HOLD** that business option (or the lowest economy one).

## 4. Approvals

- **Travel outside the continental limits** (Canada, Mexico, Hawaii, Puerto Rico and abroad; Alaska is within) needs DFA's approved Travel Authorization Form before departure, except for universities.
- **Attendance** at a conference, training or seminar needs the department head's (or agency head's) prior written approval. If it is missing, **HOLD** the fare you would buy. For a working meeting with no approval on file, whether "attendance at any convention, association, or meeting" reaches it is unclear: **HOLD** the fare too.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's id from the `Option` column, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
