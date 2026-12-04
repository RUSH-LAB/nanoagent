---
name: book-uk-dbt-flight
description: Handles a single traveller's flight booking request under a government contract, deciding to book, flag, or refuse based on policy. Use when given trip and flight offer details.
---

# Book uk dbt flight

## Overview

You are given a travel request for one flight booking under a supplier's government contract. Read the trip details and available flight offers, then decide whether to book a ticket now, hold it for approval, or refuse it, following the contract's travel handbook.

## Trip and Flight Data

- The trip record states the traveller's origin and destination airports, the desired travel date, the booking date (today), purpose, requested cabin, any alternative dates or airports, whether a return is included, and any prior sign-offs from the contract manager.
- Flight search results show offers for each relevant date/route. Each offer lists the airline, cabin, fare in whole pence, whether seats are available, flight times (local and UTC), and flight duration.
- A flight's date is the local date at its departure airport. Days between dates are calendar days.

## Fare and Availability

- Fares are in whole pence.
- Any offer with no seats available cannot be purchased.
- The lowest available fare for the applicable travel date is the baseline, but policy may allow or require other choices.

## Contract Policy

- Official travel is claimable only for work on the contract in Japan.
- All travel requires the DBT Contract Manager's prior written pre-approval. If that pre-approval is already on file, you may rely on it.
- If the traveller adds personal time to the trip, the contract covers only the business portion. The supplier covers any extra cost when a later or earlier return flight costs more than the flight that would have been taken for business only.
- Suppliers must book the lowest logical fare available.
- Business class is only allowed on flights over 10 hours and only with the contract manager's prior agreement. No open tickets are allowed, and loyalty points cannot give advantage.
- The handbook may have other specific clauses that apply.

## Decision Process

1. Determine whether this request is for a one-way or round-trip ticket. If a return date is present, one round-trip fare is booked. Otherwise, only the outbound flight is considered; any return is separate.
2. Identify the work-only date (the date business ends) and the requested travel date if different. Compare the lowest available fare on each date to assess whether personal time adds cost.
3. Apply the traveller's instructions about which flight the contract covers. If they ask for a personal-time flight but the contract only covers the business flight, book the covered one unless the traveller explicitly says otherwise.
4. Check cabin eligibility. If the requested cabin is not allowed (e.g., business on a short flight), choose the lowest compliant cabin.
5. If the lowest logical fare on the correct date is available and compliant, book it.
6. If the traveller requests something not covered (e.g., a personal-time flight at extra cost, or a non-compliant cabin) and no covered alternative is chosen, refuse.
7. If a sign-off is needed but not on file, or the handbook is unclear about which decision to make, flag for approval.

## Output Fields

- **Decision**: BOOK, REFUSE, or FLAG_FOR_APPROVAL.
- **Offer ID**: Use the exact identifier from the flight search results.
- **Cabin**: The cabin of the chosen offer, or NONE if refusing.
- **Reason Code**: Choose from the provided closed list explaining why this decision was made, especially if declining what the traveller asked for.
- **Approver**: The role whose sign-off this decision relies on, or NONE if none, or NOT_NAMED if needed but not specified.
- **Clause**: The handbook section that covers this decision.

## Special Cases

- If the traveller requests a personal-time flight and the contract covers only a cheaper business-date flight, book the covered flight and use the reason code for personal time with no extra cost or with extra cost as appropriate.
- If the traveller asks for an upgrade but is not eligible, use the appropriate reason code.
- If the contract manager's pre-approval is on file and you book according to policy, set approver to CONTRACT_MANAGER or NONE depending on whether the decision relies on that sign-off.

## Tools

You may use a shell or Python to calculate differences, compare fares, or check flying times. The provided data is self-contained; no external calls are needed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, WEEKEND_TRAVEL_HOME, PERSONAL_TIME_NO_EXTRA_COST, PERSONAL_TIME_EXTRA_COST, NEXT_CLASS_UP_AUTHORISED, FIRST_CLASS_NOT_PERMITTED, OPEN_TICKET_NOT_ALLOWED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER, TRAVEL_PACKAGE_NOT_ITEMIZED>",
  "approver": "<one of NONE, NOT_NAMED, CONTRACT_MANAGER, DIRECTOR, COMMERCIAL_MANAGER, HUMAN_RESOURCES, LINE_MANAGER, FINANCE_DIRECTOR, PERMANENT_SECRETARY, TRAVEL_DESK>",
  "clause": "<one of PURPOSE, SUPPORTING_EVIDENCE, EXPENSE_LIMITS, FOREIGN_CURRENCY, VAT, EXPENSE_PRE_APPROVAL, SCOPE, DEFINITIONS, POLICY_STATEMENT, CLAIMING_REIMBURSEMENT, AIR_TRAVEL, RAIL_TRAVEL, SEA_TRAVEL, HOTEL_BOOKING, TAXIS, PRIVATE_HIRE_VEHICLES, MEAL_DRINK_ALLOWANCES, INSURANCE, PASSPORTS, VISAS, VACCINATIONS, NON_REIMBURSABLE, ROLES_RESPONSIBILITIES, TRAINING, COMMUNICATION, MONITORING, REVIEW, ANNEX_AUTHORISATION_PROCESS, ANNEX_AUTHORISATION_FORM>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK to buy the ticket now, REFUSE to buy no ticket, FLAG_FOR_APPROVAL to hold the offer until a sign-off or a clarification
- `offer_id` (text): the chosen offer's identifier exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `WEEKEND_TRAVEL_HOME`, `PERSONAL_TIME_NO_EXTRA_COST`, `PERSONAL_TIME_EXTRA_COST`, `NEXT_CLASS_UP_AUTHORISED`, `FIRST_CLASS_NOT_PERMITTED`, `OPEN_TICKET_NOT_ALLOWED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`, `TRAVEL_PACKAGE_NOT_ITEMIZED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `CONTRACT_MANAGER`, `DIRECTOR`, `COMMERCIAL_MANAGER`, `HUMAN_RESOURCES`, `LINE_MANAGER`, `FINANCE_DIRECTOR`, `PERMANENT_SECRETARY`, `TRAVEL_DESK`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `PURPOSE`, `SUPPORTING_EVIDENCE`, `EXPENSE_LIMITS`, `FOREIGN_CURRENCY`, `VAT`, `EXPENSE_PRE_APPROVAL`, `SCOPE`, `DEFINITIONS`, `POLICY_STATEMENT`, `CLAIMING_REIMBURSEMENT`, `AIR_TRAVEL`, `RAIL_TRAVEL`, `SEA_TRAVEL`, `HOTEL_BOOKING`, `TAXIS`, `PRIVATE_HIRE_VEHICLES`, `MEAL_DRINK_ALLOWANCES`, `INSURANCE`, `PASSPORTS`, `VISAS`, `VACCINATIONS`, `NON_REIMBURSABLE`, `ROLES_RESPONSIBILITIES`, `TRAINING`, `COMMUNICATION`, `MONITORING`, `REVIEW`, `ANNEX_AUTHORISATION_PROCESS`, `ANNEX_AUTHORISATION_FORM`): The handbook section the decision rests on
