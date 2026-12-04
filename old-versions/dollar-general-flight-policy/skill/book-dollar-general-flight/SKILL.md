---
name: book-dollar-general-flight
description: Books, refuses, or flags a single flight booking per the travel handbook, returning decision, offer_id, reason_code, approver, clause. Use when handling a flight booking request.
---

# Book dollar general flight

## Task

You are processing one traveller's flight booking request. Use the trip record and the flight search results given in the message. The booking date in the trip record is the current date in the simulated calendar, so ignore the real‑world date.

## Decision

Choose exactly one of:

- **BOOK**: the company buys a ticket now.
- **REFUSE**: the company buys no ticket for this request.
- **FLAG_FOR_APPROVAL**: the ticket waits for a required approval, or the handbook's wording leaves the answer open.

## What ticket is being decided

- If the trip record gives no return date, the ticket is the one‑way fare out.
- If the trip record gives a return date, the ticket is one round‑trip fare.
- A separate return booking, when the trip record gives no return date, is not part of this decision.

## Choosing a flight offer

- Ignore offers that are sold out.
- Fares are in whole cents of the relevant currency.
- Choose the lowest‑priced compliant offer.
- A one‑stop or connecting flight must be considered when it saves $100 or more (10000 cents or more) compared with the traveller's requested routing; then the lowest fare overall is bought, even against a nonstop request. A saving under $100 keeps the requested routing.
- Travellers may not specify a preferred carrier.
- Airports within 50 miles are valid options.
- The traveller's stated routing, cabin, airline, and time preferences are requests, not entitlements. If policy requires a different choice, the reason code explains why.
- Use the offer identifier exactly as listed, and use that offer's own cabin.

## Class rules

- On domestic flights within North America, the required class is economy, with no exceptions.
- On flights from North America to another continent, the required class is business.
- On other flights within the same continent, the required class is economy.
- Exceptions require a company officer's written approval to the travel administrator.

## Required approvals

- A store support center employee's trip must be pre‑approved by their senior manager or higher.
- A store employee's out‑of‑town trip must be pre‑approved by their district manager or above.
- The trip record shows any approvals already on file.
- If the required approval is missing, choose FLAG_FOR_APPROVAL and name the role that must approve.
- If the handbook names no role for an approval that is still required, indicate that no role was named.
- If a BOOK decision relies on an approval already on file, the approver is that role.

## Advance booking

- Reservations should be made at least 14 days before departure.
- Under 7 days requires a valid business reason and officer approval. If that approval is not on file, choose FLAG_FOR_APPROVAL.
- Between 7 and 13 days is allowed with no extra approval unless another rule applies.

## Reason code, approver, and clause

The handbook accepts several codes for some decisions; always write this one form:

- `reason_code`: when the ticket bought is the lowest compliant fare (including a connection bought over a requested nonstop because it saves $100 or more), write `LOWEST_FARE`. Otherwise pick the code from the closed list that names the rule that decided the case.
- `approver`: for a `BOOK`, the role whose pre-approval of the trip is already on file (`NONE` only when no sign-off is on file and none is needed). For a `FLAG_FOR_APPROVAL`, the role that must still approve, or `NOT_NAMED` when the handbook names no role. For a `REFUSE`, `NONE`.
- `clause`: the handbook section that carries the rule that chose the offer: `LOWEST_AIRFARE` for the lowest-fare rule (including the $100 connection test), `CLASS_OF_SERVICE` for the domestic coach rule, `INTERNATIONAL_TRAVEL` for the intercontinental business rule, `ADVANCED_BOOKING` for the advance-purchase rule, `TRAVEL_AUTHORIZATION` for a missing pre-approval.
- If the handbook's wording is unclear, choose FLAG_FOR_APPROVAL rather than guessing.
- If no compliant offer exists, choose REFUSE.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, INTERCONTINENTAL_BUSINESS_CLASS, CLASS_EXCEPTION_APPROVED, SHORT_NOTICE_APPROVED, REQUESTED_TIME_WINDOW, COMBINED_TRIP_NO_EXTRA_COST, COMBINED_TRIP_EXTRA_COST, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, SENIOR_MANAGER, DISTRICT_MANAGER, COMPANY_OFFICER, TRAVEL_ADMINISTRATOR, DEPARTMENT_HEAD, DEPARTMENT_VICE_PRESIDENT, DIRECTOR_ADMINISTRATIVE_SERVICES, CARD_ADMINISTRATOR, STORE_MANAGER, CONTROLLER, HUMAN_RESOURCES, PROJECT_MANAGER>",
  "clause": "<one of PURPOSE_AND_SCOPE, RESPONSIBILITY, CORPORATE_CARD, APPROVED_USES, CARD_EXPENSES, ARRANGING_TRAVEL, TRAVEL_AUTHORIZATION, PURPOSE_OF_TRIP, ADVANCED_BOOKING, BOOKING_ONLINE, PREFERRED_AIRLINES, SPOUSE_AND_PERSONAL, INTERNATIONAL_TRAVEL, AIR_TRAVEL, AIRLINE_RESERVATIONS, CLASS_OF_SERVICE, LOWEST_AIRFARE, CHANGING_RESERVATIONS, FREQUENT_FLYER, UNUSED_TICKETS, SATURDAY_STAY, TRAVELING_TOGETHER, DELAYS, LUGGAGE, RENTAL_CARS, HOTELS, EMPLOYEE_MEALS, FAMILY_EXPENSES, BAGGAGE_CHARGES, NON_REIMBURSABLE, REIMBURSEMENT_EXCEPTIONS>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): Whether the ticket is bought now, held for approval or not bought
- `offer_id` (text): The id of the offer bought or held, exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `INTERCONTINENTAL_BUSINESS_CLASS`, `CLASS_EXCEPTION_APPROVED`, `SHORT_NOTICE_APPROVED`, `REQUESTED_TIME_WINDOW`, `COMBINED_TRIP_NO_EXTRA_COST`, `COMBINED_TRIP_EXTRA_COST`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SENIOR_MANAGER`, `DISTRICT_MANAGER`, `COMPANY_OFFICER`, `TRAVEL_ADMINISTRATOR`, `DEPARTMENT_HEAD`, `DEPARTMENT_VICE_PRESIDENT`, `DIRECTOR_ADMINISTRATIVE_SERVICES`, `CARD_ADMINISTRATOR`, `STORE_MANAGER`, `CONTROLLER`, `HUMAN_RESOURCES`, `PROJECT_MANAGER`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE_AND_SCOPE`, `RESPONSIBILITY`, `CORPORATE_CARD`, `APPROVED_USES`, `CARD_EXPENSES`, `ARRANGING_TRAVEL`, `TRAVEL_AUTHORIZATION`, `PURPOSE_OF_TRIP`, `ADVANCED_BOOKING`, `BOOKING_ONLINE`, `PREFERRED_AIRLINES`, `SPOUSE_AND_PERSONAL`, `INTERNATIONAL_TRAVEL`, `AIR_TRAVEL`, `AIRLINE_RESERVATIONS`, `CLASS_OF_SERVICE`, `LOWEST_AIRFARE`, `CHANGING_RESERVATIONS`, `FREQUENT_FLYER`, `UNUSED_TICKETS`, `SATURDAY_STAY`, `TRAVELING_TOGETHER`, `DELAYS`, `LUGGAGE`, `RENTAL_CARS`, `HOTELS`, `EMPLOYEE_MEALS`, `FAMILY_EXPENSES`, `BAGGAGE_CHARGES`, `NON_REIMBURSABLE`, `REIMBURSEMENT_EXCEPTIONS`): The handbook section the decision rests on
