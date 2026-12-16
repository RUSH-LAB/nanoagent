---
name: book-fsd-africa-flight
description: Decide which flight to buy for an FSD Africa traveller under the Travel & Expense Policy (version 4.0, March 2024), from the booking tool's search results, or whether to hold or refuse the request.
---

# Book a flight under FSD Africa's Travel & Expense Policy

The request comes from the traveller or a colleague: who flies (role, job grade, whether they sit on the ExCo or the Board), where and when, why, the class asked for, and any sign-offs. The booking tool's export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Cabin`, `Fare (USD)`, `Availability` (`Sold out` cannot be bought), `Refundable`, `Flight`, `From`, `Departs`, `To`, `Arrives` (local times) and `Duration` (the flight's scheduled time). An option with two rows is a connection.

## 1. Who and what the policy pays for

- The policy covers staff, Board and committee members, contractors and consultants. A relative travelling with a staff member is not covered, and neither is a personal trip such as a holiday: **REFUSE**.

## 2. Which flights can be bought

- Only options with seats (`Available`) and that land before the traveller is due at the meeting or event.
- Non-refundable fares, unless a flexible fare is approved (section 5).
- **The lowest cost direct flight.** When a nonstop is available, buy the cheapest nonstop of the class, even when a connection is cheaper. Only when there is no nonstop, buy the cheapest itinerary.
- **Group travel.** No more than three members of the ExCo or the Board should travel on the same flight. For a traveller on the ExCo or the Board, an option whose flight already carries three of them is passed over when another nonstop is open.

## 3. The class of travel

Economy is the default. The policy's table:

- All flights within Africa (both ends in Africa): economy.
- All consultants: economy.
- Flights to attend training, regardless of duration: economy.
- Remote workers travelling to work events, regardless of where they live: economy.
- Non-executive directors: business, not expected to be more than 3 flights per year. Executive directors: business, not expected to be more than 8 flights per year.
- Intercontinental flights (between Africa and elsewhere) of more than 7 hours' duration for employees in JG6 and above: business. "More than" is strict: a flight of exactly 7 hours is not more than 7 hours, and JG6 itself qualifies.

When business is asked for:

- If the traveller is a director, and the trip is intercontinental and within their number of flights for the year: **BOOK** the cheapest direct business fare.
- If the traveller is a director flying **within Africa**, the table gives both rows (economy for flights within Africa, business for directors) and does not say which wins. The policy sends any doubt over the class to the Director Corporate Services: **HOLD** either reading's fare, the cheapest direct business fare or the cheapest direct economy fare. Likewise when a director is beyond their number of flights for the year.
- If a staff member qualifies under the long-flight row (intercontinental, every flight over 7 hours, JG6 or above, not a training trip): **BOOK** the cheapest direct business fare.
- Otherwise business is not permitted, however long the flight: **BOOK** the cheapest direct economy fare. Anything above the policy would be at the traveller's own cost.

When economy is asked for: **BOOK** the cheapest direct economy fare. A staff member entitled to business may choose a lower class.

## 4. Lounges and legroom

For flights of more than 4 hours, lounge access and an extra-legroom economy seat are allowed. They change neither the class nor the fare chosen.

## 5. Flexible fares

Fully flexible (refundable) tickets are permitted only in exceptional circumstances, and only with the approval of both the Director Corporate Services (DCS) and the Chief Financial Officer (CFO) before booking.

- Plans that are fixed are not exceptional: **BOOK** the cheapest direct non-refundable economy fare.
- Plans that may still move, with both approvals: **BOOK** the cheapest direct refundable economy fare.
- Plans that may still move, with only one of the two approvals: **HOLD** the cheapest direct refundable economy fare for the other.

## Output format

Explain briefly which rules decide it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, one `Offer: <Option>` line naming the option booked or held (when the rules allow several, name any one of them), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
