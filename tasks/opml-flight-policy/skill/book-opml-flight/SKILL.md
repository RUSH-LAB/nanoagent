---
name: book-opml-flight
description: Decides whether to book, refuse, or flag a flight request, picking the offer_id and reason_code under travel policy. Use when given trip details and flight offers.
---

# Book opml flight

## Job
Decide the single flight booking for one traveller. Use the trip record and the flight offers supplied in the message, together with the travel policy. Choose one of three actions: book a specific offer now, refuse to book any ticket, or flag an offer for approval.

## Conventions
- Fares are in pence and are not rounded.
- Times are local to the airport unless stated as UTC; there is no daylight saving.
- A flight’s date is the local departure date at its origin airport.
- Days between dates are calendar days.
- The decision covers one ticket: the outbound one-way fare unless the trip gives a return date, in which case it is one round-trip fare. If no return date is given, the return is booked separately and is not part of this decision.

## Policy checks
- Travel means business travel outside the normal workplace. Commutes and travel between home and the normal workplace are not covered.
- Business accounts or project funds may not pay for personal travel.
- The trip and its costs must be approved by the relevant project manager or line manager before booking.
- If the request was submitted fewer than five calendar days before travel, the urgent-travel approver’s approval is also required.
- A subcontractor must have a contract covering the whole trip.
- For client- or donor-funded projects:
  - the client or prime contractor must approve the travel in writing in advance;
  - any flag-carrier rule imposed by the funder must be followed, so only the required flag carriers may be used.
- The default cabin is flexible economy: an economy offer that is refundable or changeable without a fee. A non-refundable economy offer is a restricted saver fare and may not be booked unless written permission allows it or a higher cabin.
- A higher cabin may be booked only if the client contract or the client’s or donor’s written approval expressly allows it.
- Choose the most cost-effective, direct route available among compliant offers.

## Selecting an offer
1. Start with all offers that match the required direction and travel date.
2. Discard offers with no seats available.
3. Discard offers that do not meet the cabin and flag-carrier rules above.
4. From the remaining compliant offers, choose the lowest fare. If fares tie, choose the fewest stops; if still tied, choose the shorter total travel time.

## Decision
- **BOOK** when a compliant offer exists and all required approvals are already on file.
- **REFUSE** when no compliant offer exists, or the trip is outside policy: personal travel, no valid contract, a required approval is missing, or the funder’s rules forbid the booking.
- **FLAG_FOR_APPROVAL** when a compliant offer exists but an approval that is not yet on file is required, or when the handbook’s wording leaves the correct action open. In that case, hold the best compliant offer.

## Reason and approver
- When the action differs from what the traveller requested, the reason code explains why the requested option was declined: for example, a non-permitted cabin or a non-permitted carrier.
- Choose one reason code, one approver role, and one handbook section from the supplied closed lists.
- Use `NONE` for the approver when the decision relies on no individual’s sign-off, even if other sign-offs are on file. Use the “not named” option when a sign-off is needed but the policy does not name a role.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, FLEXIBLE_ECONOMY_POLICY, DIRECT_OPTION_WITHIN_BUDGET, DIRECT_OPTION_OVER_BUDGET, CLIENT_PERMITS_PREMIUM_CABIN, PREMIUM_CABIN_NOT_PERMITTED, PREMIUM_CABIN_APPROVED, FLY_AMERICA_US_CARRIER_REQUIRED, PIA_INTERNATIONAL_NOT_PERMITTED, CARRIER_NOT_APPROVED, URGENT_TRAVEL_APPROVED, COMMUTE_NOT_TRAVEL, SUBCONTRACT_NOT_COVERING_TRIP, RAIL_NOT_CHEAPER, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, CANDIDATE_TRIP_NOT_COVERED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, PROJECT_MANAGER, LINE_MANAGER, PRACTICE_LEAD, ACCOUNTABLE_MANAGER, OFFICE_ADMINISTRATOR, TSSM, CLIENT_OR_DONOR, CHIEF_FINANCIAL_OFFICER, CHIEF_OPERATING_OFFICER, CHIEF_EXECUTIVE, HUMAN_RESOURCES, DIRECTOR, VICE_PRESIDENT, DEPARTMENT_HEAD, TRAVEL_DEPARTMENT>",
  "clause": "<one of DEFINITIONS, DOCUMENT_INFORMATION, PURPOSE, SCOPE_OF_POLICY, PRINCIPLES, BOOKING_TRAVEL, PROJECT_TRAVEL, CORPORATE_TRAVEL, PERSONAL_TRAVEL, FINANCIAL_RESPONSIBILITY, DUTY_OF_CARE, SERVICE_PROVIDERS, RESPONSIBILITIES, GENERAL_PROVISIONS, AIR_CLASS_AND_RATES, FLIGHT_CARRIERS, CAR_TRAVEL, TRAINS, HOTEL_BOOKINGS, PER_DIEM, INSURANCE, EMERGENCY, FITNESS_AND_VACCINATIONS, SECURITY, VISAS, BOARDING_PASSES, FURTHER_INFORMATION>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): The action taken
- `offer_id` (text): The offer booked or held, exactly as the search writes it; empty text `""` when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `FLEXIBLE_ECONOMY_POLICY`, `DIRECT_OPTION_WITHIN_BUDGET`, `DIRECT_OPTION_OVER_BUDGET`, `CLIENT_PERMITS_PREMIUM_CABIN`, `PREMIUM_CABIN_NOT_PERMITTED`, `PREMIUM_CABIN_APPROVED`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `PIA_INTERNATIONAL_NOT_PERMITTED`, `CARRIER_NOT_APPROVED`, `URGENT_TRAVEL_APPROVED`, `COMMUTE_NOT_TRAVEL`, `SUBCONTRACT_NOT_COVERING_TRIP`, `RAIL_NOT_CHEAPER`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `CANDIDATE_TRIP_NOT_COVERED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `PROJECT_MANAGER`, `LINE_MANAGER`, `PRACTICE_LEAD`, `ACCOUNTABLE_MANAGER`, `OFFICE_ADMINISTRATOR`, `TSSM`, `CLIENT_OR_DONOR`, `CHIEF_FINANCIAL_OFFICER`, `CHIEF_OPERATING_OFFICER`, `CHIEF_EXECUTIVE`, `HUMAN_RESOURCES`, `DIRECTOR`, `VICE_PRESIDENT`, `DEPARTMENT_HEAD`, `TRAVEL_DEPARTMENT`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `DEFINITIONS`, `DOCUMENT_INFORMATION`, `PURPOSE`, `SCOPE_OF_POLICY`, `PRINCIPLES`, `BOOKING_TRAVEL`, `PROJECT_TRAVEL`, `CORPORATE_TRAVEL`, `PERSONAL_TRAVEL`, `FINANCIAL_RESPONSIBILITY`, `DUTY_OF_CARE`, `SERVICE_PROVIDERS`, `RESPONSIBILITIES`, `GENERAL_PROVISIONS`, `AIR_CLASS_AND_RATES`, `FLIGHT_CARRIERS`, `CAR_TRAVEL`, `TRAINS`, `HOTEL_BOOKINGS`, `PER_DIEM`, `INSURANCE`, `EMERGENCY`, `FITNESS_AND_VACCINATIONS`, `SECURITY`, `VISAS`, `BOARDING_PASSES`, `FURTHER_INFORMATION`): The handbook section the decision rests on
