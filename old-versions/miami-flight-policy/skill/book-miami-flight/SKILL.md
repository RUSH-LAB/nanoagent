---
name: book-miami-flight
description: Books or refuses a university traveller's flight per the travel handbook, flagging when approval is needed. Use it when asked to decide a flight booking.
---

# Book miami flight

## Inputs
The request supplies the trip record, the available flight offers, and the university travel handbook rules. Use those values directly; the original booking tools are not available. You may use your own shell or Python for any calculations.

## Decision
Choose one outcome:
- Buy the ticket now, selecting the offer to buy.
- Refuse, buying no ticket for this request.
- Hold an offer for approval, selecting the offer to hold.

Buy now only when the handbook clearly permits the ticket and every required approval is already recorded. Refuse when the trip is outside the handbook's scope, when the handbook forbids the ticket, or when no compliant offer and no approval path exists. Hold when a required approval is missing or the handbook's wording leaves the answer open.

## Approvals
The handbook requires prior approval for university travel. Determine which roles must sign off for this traveller: the supervisor and the supervising dean or vice president; faculty also need faculty affairs. The trip record lists approvals already on file. If all required approvals are recorded, this condition is satisfied. If one is missing, hold the offer you would otherwise book and name the missing role. If a sign-off is needed but the handbook names no role, use the unnamed-role option.

## Fares and class
- Fares are whole US cents for one passenger; compare them exactly. Do not round or convert.
- The lowest logical fare is the lowest-priced available offer that meets the trip's schedule and routing.
- A selected offer is compliant if it is the lowest logical fare or at most $200 more. A higher fare, or any other exception, needs a documented business justification and, unless already approved on file, advance approval by an executive vice president or designee.
- A premium-economy or comfort-plus ticket needs an appropriate business reason only when the flight is under four hours. A first- or business-class ticket needs one only when the flight is under eight hours. A flight at or past the limit is not under it.
- If the traveller requested a class above economy, check whether that class is permitted for the flight's duration and within the fare margin. If it is, select the lowest-priced offer in that class. If not, select the lowest compliant offer in the lowest allowed class, unless an approved exception permits otherwise.

## Ticket and schedule
- This request buys one ticket: the outbound one-way fare, unless the trip record shows a return journey on a later date. If it does, buy one round-trip fare. Otherwise the return is a separate booking and not part of this decision.
- A flight's date is the local date at the airport where it departs. Times are supplied as local at each airport and in UTC, with no daylight-saving adjustment. Days between dates are calendar days. Treat the booking date in the trip record as today.
- Make reasonable efforts to get the lowest fare within two hours of a stated desired departure or arrival time. If no desired time is stated, use only the date.
- If several offers are otherwise equally compliant, prefer the one that best matches the traveller's stated preferences; if still tied, choose the one listed first in the available offers.

## Reason, approver and section
- Choose the reason code from the supplied closed list that exactly explains the outcome. If the ticket you chose differs from what the traveller asked for, the reason code must explain why the requested option was declined.
- Choose the approver role from the supplied closed list. Use none when this decision does not depend on anyone's sign-off, even if a sign-off for something else is on file. Use a named role when the decision depends on that role's recorded or awaited sign-off. Use the unnamed-role option when a sign-off is needed but the handbook names no role.
- Choose the handbook section from the supplied closed list that the decision rests on. The airfare rules (the lowest logical fare, the $200 margin, and the business reason a premium-economy, first or business ticket needs) are in the handbook's AIR TRAVEL part of its PROCEDURE section (`AIR_TRAVEL`); the prior-approval rule is in its `POLICY` section.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, REQUESTED_TIME_WINDOW, FARE_WITHIN_TOLERANCE, BUSINESS_REASON_MISSING, BUSINESS_REASON_DOCUMENTED, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, COMPANION_UNIVERSITY_ROLE, PERSONAL_EXTENSION_COMPARISON, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, SAME_CLASS_AS_CUSTOMER, TRAVEL_PACKAGE_NOT_ITEMIZED>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, DEPARTMENT_HEAD, DEAN, VICE_PRESIDENT, FACULTY_AFFAIRS, EXECUTIVE_VICE_PRESIDENT, TRAVEL_MANAGEMENT, TRAVEL_INCORPORATED, RISK_MANAGEMENT, PROVOST, CHIEF_FINANCIAL_OFFICER, SPONSORED_PROGRAMS, HUMAN_RESOURCES>",
  "clause": "<one of PURPOSE, SCOPE, POLICY, DEFINITIONS, PROCEDURE, AIR_TRAVEL, LODGING, CAR_RENTAL, INTERNATIONAL_TRAVEL, BOOKING_FOR_OTHERS, APPROVAL_SIGNATURES, APPLICABILITY>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK buys the offer now, REFUSE buys no ticket, FLAG_FOR_APPROVAL holds the offer
- `offer_id` (text): The id of the offer bought or held; empty when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `REQUESTED_TIME_WINDOW`, `FARE_WITHIN_TOLERANCE`, `BUSINESS_REASON_MISSING`, `BUSINESS_REASON_DOCUMENTED`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `COMPANION_UNIVERSITY_ROLE`, `PERSONAL_EXTENSION_COMPARISON`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `SAME_CLASS_AS_CUSTOMER`, `TRAVEL_PACKAGE_NOT_ITEMIZED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `DEPARTMENT_HEAD`, `DEAN`, `VICE_PRESIDENT`, `FACULTY_AFFAIRS`, `EXECUTIVE_VICE_PRESIDENT`, `TRAVEL_MANAGEMENT`, `TRAVEL_INCORPORATED`, `RISK_MANAGEMENT`, `PROVOST`, `CHIEF_FINANCIAL_OFFICER`, `SPONSORED_PROGRAMS`, `HUMAN_RESOURCES`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE`, `SCOPE`, `POLICY`, `DEFINITIONS`, `PROCEDURE`, `AIR_TRAVEL`, `LODGING`, `CAR_RENTAL`, `INTERNATIONAL_TRAVEL`, `BOOKING_FOR_OTHERS`, `APPROVAL_SIGNATURES`, `APPLICABILITY`): The handbook section the decision rests on
