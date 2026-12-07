---
name: book-lsu-flight
description: Decide which flight to buy for an LSU traveller under PM-13 (University Travel), from the booking agency's search results, or whether to hold or refuse the request.
---

# Book a flight under LSU's PM-13 (University Travel)

The request comes from the traveller or a travel coordinator: who flies (an employee, a student, a job candidate, or a relative of one), the campus, where and when, why, the class asked for, how much the traveller will pay toward a dearer ticket, any airline wish and its reason, any medical accommodation on file, the State Department advisory for the destination, and the approvals already signed. The booking agency's export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Cabin`, `Fare (USD)`, `Availability` (`Sold out` cannot be bought), `Refundable`, `Direction` (`Outbound`, or `Return` for a round-trip fare), `Flight`, `From`, `Departs`, `To`, `Arrives` (local times) and `Duration` (the flight's scheduled time). An option with several rows is a connection or a round trip.

Decide one of **BOOK** an option (buy it now), **HOLD** an option (keep it until someone signs it off, or because PM-13's words leave the answer open), or **REFUSE** (the University buys no ticket).

## 1. Who and what the University pays for

- A spouse or child of an employee: public funds may not pay for them, even when the employee's own trip is authorized. **REFUSE**.
- A personal trip (personal days, a side trip of one's own): **REFUSE**.
- A job candidate's trip to look for housing: not interview travel. **REFUSE**.
- A job candidate, and the candidate's spouse, travelling to the interview with written authorization, are covered like an employee.

## 2. Which options can be bought

- Only options with seats that land in time for what the trip is for (when the request gives a time by which the traveller must land).
- **The lowest logical airfare**: the cheapest available economy option that lands in time. It is a non-refundable fare: a wish for a refundable ticket does not change it.
- An airline asked for because of its frequent flyer miles, points or status never counts: favouring an airline for rewards when it costs more breaks the policy. Buy the lowest logical fare.
- A cheaper fare found outside the contracted agency is only bought through an exemption, which needs a saving of more than 10% **and** at least $200 against the agency's fare (the agency's service fee not counted). Without it, buy the agency's lowest logical fare.

## 3. The class of travel

The University pays at most the lowest logical economy fare; a traveller who wants a better cabin pays the difference. Compare a dearer cabin with the economy fare on the same flights.

**Business asked for:**

- If the cheapest business option costs no more than the economy fare, **BOOK** it.
- If a medical accommodation is on file with the right office (the Office of Civil Rights & Title IX for an employee, Disability Services in the Office of the Dean of Students for a student; a doctor's note alone does not count), **BOOK** the cheapest business option.
- **International travel** (to a destination outside the 50 states, the District of Columbia, Puerto Rico, the U.S. Virgin Islands, American Samoa, Guam and Saipan) with a flight segment of **more than 10 hours** (strictly over 600 minutes, one segment at a time; segments never add up and layovers never count): the University allows the business rate up to 110% of the economy fare.
  - Business at or under 110% of economy: **BOOK** business.
  - Over 110%, and the traveller pays the whole difference over economy: **BOOK** business.
  - Over 110%, and the traveller will not pay even the part above 110%: **BOOK** the economy option.
  - Over 110%, and the traveller pays the part above 110% but not the whole difference: PM-13 does not say whether 110% is a cap the traveller tops up or a condition. **HOLD** the business option (or the economy one).
- Otherwise (domestic travel, or no segment over 10 hours): if the traveller pays the whole difference (up to the amount they name), **BOOK** business; if not, even by a dollar, **BOOK** the economy option.

**Premium economy asked for** (domestic):

- The traveller pays the whole difference: **BOOK** premium economy.
- Otherwise, without a supervisor's approval for a preferred seat: **BOOK** the economy option.
- With that approval, and the extra cost within the lesser of 10% of the economy fare and $100: PM-13 does not say whether premium economy is a "preferred seat". **HOLD** premium economy (or the economy option).

## 4. Approvals

Every trip needs its travel authorization from the traveller's supervisor or fiscal authority. On top of that:

- **International travel** needs, before departure, the approval of the campus's Entity Head designee named in PM-13's Appendix B: the Director of Global Travel for LSU A&M (the Baton Rouge campus), the Chancellor for LSU Alexandria.
- Travel to a **High Risk Region** (a State Department Level 4, Do Not Travel, destination) needs, in addition, the Appendix B high-risk approval: the Provost (or the Vice Provost) for LSU A&M, the Chancellor (or the Executive Vice Chancellor for Administration) for LSU Alexandria.

If a needed approval is not signed yet, do not buy: **HOLD** the option you would otherwise book.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's id from the `Option` column, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
