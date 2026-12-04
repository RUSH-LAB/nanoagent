---
name: book-nebraska-flight
description: Decides whether a public university system should book a traveller's flight, and which offer to choose, under its travel policy. Use it for a single flight booking request.
---

# Book nebraska flight

## Job
Handle one traveller's flight booking request under the public university system's travel policy. Use only the trip record and the flight offers in the task input. You may use a shell or Python to compare fares and times, but the answer must be based on the data provided.

## What the task input gives you
The trip record describes the traveller, origin, destination, local travel date, any return date, purpose, any arrival deadline, requested cabin, whether the traveller pays for an upgrade, and approvals already on file.

The flight offers list each candidate ticket with its listed identifier, carrier, cabin, fare in cents, whether seats are available, stops, and each segment's local and UTC times. Times have no daylight saving.

## Ticket to decide
One ticket is decided:
- If the trip record has a return date, choose a round-trip offer.
- If it does not, choose the one-way outbound offer; the return is booked separately and is not part of this decision.

A flight's date is the local date where it leaves. Use calendar days between dates.

## Policy rules
- Only reasonable, necessary, approved university business travel is covered. Personal travel and companions are not covered.
- Pre-trip approval by the supervisor approver and financial approver is required. If the trip record does not show either, hold the offer for that approval.
- Choose the most economical offer that meets the trip's approved goals. Business purpose, time in transit, special needs, and cost efficiency all count.
- An offer arriving after the arrival deadline does not meet the trip's goals.
- An offer without seats available cannot be bought.
- The fare may not exceed the coach or main cabin rate; equality is allowed.
- If the chosen offer is not the lowest listed fare, the reason must explain why the lower-priced offers were not chosen.
- Upgrades are the traveller's personal responsibility. If the traveller asks for a higher cabin, apply the upgrade rule and choose the matching reason.
- International travel, meaning outside the United States or requiring a passport, needs approval from the vice chancellor for business and finance and should be booked through the university-contracted agency. Non-continental United States travel may need a campus-specific approval.
- Chartered or privately owned aircraft also need the vice chancellor's approval.
- Booking a domestic flight outside the university's agency requires proof of a comparable, less expensive fare from a reputable booking site on the same day.
- Exemptions require proper documentation on file, such as an ADA accommodation plan.

## Decision
Compare fares in cents exactly; do not round.

A compliant offer meets every policy rule above. If there is a compliant offer, choose the lowest fare. If the lowest-priced offer is not compliant for a stated reason, choose the lowest-priced compliant offer and record why. If two compliant offers tie at the lowest fare, use the first one in the listed order.

- Buy now when a compliant offer exists and no approval is missing.
- Hold for approval when a required approval is missing or the policy's wording leaves the answer open.
- Buy no ticket when there is no compliant offer and no approval would make one compliant.

Use the listed identifier and cabin for the offer bought or held; use no identifier and no cabin when buying none.

Select the reason code, approver role, and handbook clause from the closed lists supplied with the answer. The approver is the role whose sign-off the decision relies on, whether already on file or still needed; use the "none" approver when the decision relies on no one's sign-off, and the "not named" approver when a sign-off is needed but no role is named. The clause is the handbook section the decision rests on. If the university books something other than what the traveller asked for, the reason code must say why.

Always choose one of the three decisions.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<the offer's id exactly as listed, or empty text when refusing>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, PRIVATE_AIRCRAFT_NOT_APPROVED, TRAVEL_AGENCY_REQUIRED, OUTSIDE_FARE_COMPARISON_NOT_MET, PRE_TRIP_REQUEST_REQUIRED, POLICY_EXEMPTION_DOCUMENTED, ARRIVAL_NEEDED_FOR_BUSINESS, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, DOUBLE_BOOKING_PROHIBITED, SAME_CLASS_AS_CUSTOMER, CANDIDATE_TRIP_NOT_COVERED>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR_APPROVER, FINANCIAL_APPROVER, VICE_CHANCELLOR_BUSINESS_FINANCE, UNIVERSITY_TRAVEL_OFFICE, ADA_COORDINATOR, EXPORT_CONTROL_OFFICE, PURCHASING_CARD_OFFICE, DEAN, DEPARTMENT_CHAIR, PROVOST, CHIEF_FINANCIAL_OFFICER, TRAVEL_MANAGER>",
  "clause": "<one of SCOPE, POLICY_STATEMENT, DEFINITIONS, UNIT_POLICIES, NON_UNIVERSITY_PERSONNEL, COMPLIANCE_AND_EXEMPTIONS, PRE_TRIP_APPROVAL, MOST_ECONOMICAL_RATES, PERSONAL_TRAVEL, BLANKET_AUTHORIZATION, PAID_DIRECTLY, PAID_BY_EMPLOYEE, PURCHASING_CARD, COMMERCIAL_AIR, AIR_BOOKING, UPGRADES, CANCELLATIONS, RENTAL_CARS, OTHER_FORMS_OF_TRAVEL, LODGING, MEAL_ALLOWANCES, EXPENSE_DEADLINE, INTERNATIONAL_TRAVEL, EXECUTIVE_MEMORANDUM, EXPORT_CONTROL, TRAVEL_WITH_STUDENTS, STUDENT_INSURANCE, APPENDIX_RECEIPTS>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK buys the named offer; REFUSE buys no ticket at all; FLAG_FOR_APPROVAL holds the named offer because a required approval is missing or the policy's wording leaves the answer open
- `offer_id` (text): The offer bought or held, exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `TRAVEL_AGENCY_REQUIRED`, `OUTSIDE_FARE_COMPARISON_NOT_MET`, `PRE_TRIP_REQUEST_REQUIRED`, `POLICY_EXEMPTION_DOCUMENTED`, `ARRIVAL_NEEDED_FOR_BUSINESS`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`, `DOUBLE_BOOKING_PROHIBITED`, `SAME_CLASS_AS_CUSTOMER`, `CANDIDATE_TRIP_NOT_COVERED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR_APPROVER`, `FINANCIAL_APPROVER`, `VICE_CHANCELLOR_BUSINESS_FINANCE`, `UNIVERSITY_TRAVEL_OFFICE`, `ADA_COORDINATOR`, `EXPORT_CONTROL_OFFICE`, `PURCHASING_CARD_OFFICE`, `DEAN`, `DEPARTMENT_CHAIR`, `PROVOST`, `CHIEF_FINANCIAL_OFFICER`, `TRAVEL_MANAGER`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `SCOPE`, `POLICY_STATEMENT`, `DEFINITIONS`, `UNIT_POLICIES`, `NON_UNIVERSITY_PERSONNEL`, `COMPLIANCE_AND_EXEMPTIONS`, `PRE_TRIP_APPROVAL`, `MOST_ECONOMICAL_RATES`, `PERSONAL_TRAVEL`, `BLANKET_AUTHORIZATION`, `PAID_DIRECTLY`, `PAID_BY_EMPLOYEE`, `PURCHASING_CARD`, `COMMERCIAL_AIR`, `AIR_BOOKING`, `UPGRADES`, `CANCELLATIONS`, `RENTAL_CARS`, `OTHER_FORMS_OF_TRAVEL`, `LODGING`, `MEAL_ALLOWANCES`, `EXPENSE_DEADLINE`, `INTERNATIONAL_TRAVEL`, `EXECUTIVE_MEMORANDUM`, `EXPORT_CONTROL`, `TRAVEL_WITH_STUDENTS`, `STUDENT_INSURANCE`, `APPENDIX_RECEIPTS`): The handbook section the decision rests on
