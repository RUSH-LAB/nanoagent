---
name: book-ipa-flight
description: Decide which flight to buy for an IPA traveller under the IPA Global Travel Manual (Version 1, October 2021) from the booking tool's search results, or whether to hold or refuse it.
---

# Book a flight under the IPA Global Travel Manual

The request comes from the traveller or a colleague: who flies (Global Team or a country office), from where, when the work begins, why, what pays, what they ask for, and the sign-offs on file. The booking tool's export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Cabin`, `Fare (USD)`, `Availability` (`Sold out` cannot be bought), `Refundable`, `Flight`, `From`, `Departs`, `To`, `Arrives` (local times) and `Duration`. An option with two rows is a connection.

## 1. What IPA pays for

- Personal travel is the traveller's own: **REFUSE**.
- A spouse's or child's flight is paid only with a bona fide business purpose for their own travel, written in the travel request and approved by the budget-holder. Sightseeing is not one: **REFUSE**.
- Leaving from somewhere other than the home base for personal reasons is disclosed in the approval, and the traveller pays any extra cost over the fare from home.

## 2. Approval

All travel is approved before booking. The Assignment Supervisor approves every trip. International travel is approved as well by the Country Director (country office staff) or the appropriate Global Team Director (Global Team staff). When one of these is missing: **HOLD** the fare the rules below choose, for the missing approver.

## 3. The fare

IPA buys the lowest economy fare (coach) that meets the business need (including arrival and departure times) via the most direct and expeditious route, and that can be changed with a fee. A fare that is not refundable can still be changed for a fee.

- Only options with seats, landing before the work begins.
- When the lowest fare is also on the most direct (fewest connections) and fastest itinerary: **BOOK** it.
- When the lowest fare connects or takes longer, and a dearer itinerary is the most direct and expeditious, the manual does not say whether "the most direct and expeditious route" picks the itinerary or only qualifies the lowest fare: **HOLD** either the lowest fare or the cheapest most direct and fastest one, for the itinerary's review.
- **Refundable fares.** The standard is a fare that can be changed with a fee, which a non-refundable fare is: a refundable fare is not bought. **BOOK** the lowest fare; a change made for business reasons is a reimbursable change fee.
- **Airline preference.** Frequent flyer programmes must not influence the choice at a cost beyond the lowest economy fare. A traveller who wants another airline pays the difference; otherwise **BOOK** the lowest fare.
- **Rest stop.** An overnight layover on an international trip is allowed when the scheduled flight time, with non-overnight connections, is more than 14 hours, the layover is no more than 24 hours, and the fare is coach.

## 4. Upgrades

Classes above economy are not reimbursable; an upgrade may be bought at the traveller's own expense. Exceptions are approved by the CFO. One may be granted for a medical reason, with a signed doctor's note no more than one year old on file.

- With a valid note and the CFO's approval: **BOOK** the cheapest fare of the class asked for.
- With a valid note but no CFO approval yet: **HOLD** that fare for the CFO.
- With no exception, the traveller paying the difference: **BOOK** the class asked for; not paying: **BOOK** the lowest economy fare.

## 5. U.S. Government-funded travel (Fly America)

Federally funded travel that starts or ends in the United States must be on a U.S.-flag carrier (American, Delta, United, Alaska, JetBlue, Southwest), or an EU airline (Air France, KLM, Lufthansa, Iberia, Aer Lingus) between the U.S. and an EU Member State under Open Skies. Cost alone, or the traveller's preference, never justifies a foreign carrier: **BOOK** the lowest such fare. The exception: a U.S. carrier that would take at least 6 hours longer than the foreign carrier.

## Output format

Explain briefly which rules decide it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, one `Offer: <Option>` line naming the option booked or held (when the rules allow several, name any one of them), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
