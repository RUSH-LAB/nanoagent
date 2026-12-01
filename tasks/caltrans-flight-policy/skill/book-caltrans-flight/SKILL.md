---
name: book-caltrans-flight
description: Handles a Caltrans employee's flight booking request for state business, choosing buy, wait, or refuse under fare and approval rules. Use it when asked to decide or book an employee's work flight.
---

# Book caltrans flight

## Job

You are deciding whether the employee's trip is covered and whether the department buys a ticket now, waits, or refuses. The message contains the trip record and the flight offers. Use a shell or Python if you like; the message is the only case data.

## One ticket and date conventions

The request covers one ticket. If the trip record has a return date, that ticket is one round-trip fare. If it has no return date, decide only the outbound one-way fare; the return is decided separately.

A flight's date is the local departure date at its origin. Times are local at each airport and are also given in UTC; no daylight-saving adjustment applies. Days between dates are calendar days. Fares are in cents; compare exact cent amounts.

## Decision

Choose one:

- `BOOK`: buy the ticket now.
- `FLAG_FOR_APPROVAL`: wait: hold a listed offer but buy nothing yet, either because a required approval is pending or the policy wording leaves the answer open.
- `REFUSE`: buy no ticket at all.

When buying or waiting, copy the listed offer's identifier exactly and give its class of service. When refusing, provide no offer identifier and no class of service. Also choose one reason code, one approver role, and one handbook section from the closed lists supplied with the answer.

If your decision relies on a sign-off already on file or still awaited, choose that approver's role. If your decision relies on no sign-off, choose the none approver even if an unrelated sign-off is on file. If a sign-off is needed but the rules name no role, choose the not-named approver.

## Fare selection

Buy the lowest-cost compliant airfare. The trip record lists two state contracted refundable fares for the city pair: a lower contracted fare and a higher contracted fare. Use the lower one when it is available. If the lower one is not available, treat the higher one as the remaining contracted option.

A non-refundable fare may be bought only when it costs less than the applicable state contracted refundable fare shown for the trip; such a fare, when it is the lowest compliant one, is bought even though it is not on the contracted carrier. For out-of-state travel, a non-refundable fare from any carrier is allowed if it is less costly than the out-of-state contracted fare; the in-state special rule about a particular carrier does not apply out of state.

Treat the traveller's stated constraints as binding: requested cabin, requested carrier, requested fare type, whether connections are acceptable, any arrival deadline, and whether an extra seat is needed. Do not choose an offer that violates them unless a rule expressly allows or requires a different choice. If the ticket you book is something other than what the traveller asked for, choose the reason code that explains why the requested option was declined.

A reason-code justification is required when the chosen ticket is on a non-contracted/non-preferred carrier, is refundable, is a domestic flight booked fewer than 7 calendar days before travel, or is an international flight booked fewer than 30 calendar days before travel.

## Coverage and approvals

The reservation system and contracted rates only cover this employee on state business. Refuse when the request is for personal travel, a companion's travel, commuting between residence and headquarters, or a teleworking employee's travel between residence and headquarters.

Out-of-state travel needs approval from the out-of-state travel approval division. If the trip record shows that approval is pending, wait. The supervisor, as the appointing authority, approves the trip. If the trip record does not show that supervisor approval, wait for it.

If no listed offer complies with these rules, refuse.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, STATE_CONTRACT_FARE, CAPACITY_CONTROLLED_FARE_AVAILABLE, CAPACITY_CONTROLLED_SOLD_OUT, NON_REFUNDABLE_BELOW_CONTRACT_FARE, NON_REFUNDABLE_NOT_BELOW_CONTRACT_FARE, SOUTHWEST_IN_STATE_FARE, NON_CONTRACT_CARRIER_JUSTIFIED, REFUNDABLE_FARE_JUSTIFIED, DOMESTIC_SHORT_NOTICE_JUSTIFIED, INTERNATIONAL_SHORT_NOTICE_JUSTIFIED, UNUSED_TICKET_CREDIT_APPLIED, EXTRA_SEAT_APPROVED, CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL, COMMUTING_NOT_REIMBURSABLE, PRIVATE_AIRCRAFT_NOT_APPROVED, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, SAME_CLASS_AS_CUSTOMER, CANDIDATE_TRIP_NOT_COVERED, DENIED_BOARDING_NOT_ALLOWED>",
  "approver": "<one of NONE, NOT_NAMED, SUPERVISOR, APPOINTING_AUTHORITY, RESOURCE_AND_INNOVATION_DIVISION, PROGRAM_TRAVEL_COORDINATOR, DIRECTOR, GOVERNORS_OFFICE, STATE_CONTROLLERS_OFFICE, ACCOUNTING, TRAVEL_AGENCY, GENERAL_SERVICES, CHIEF_FINANCIAL_OFFICER, VICE_PRESIDENT>",
  "clause": "<one of TRANSPORTATION_GENERAL, THIRD_PARTY_VENDORS, CHOOSING_MODE, EMPLOYEE_RESPONSIBILITY, SUPERVISOR_RESPONSIBILITY, COMMERCIAL_AIR_TRAVEL, NON_REFUNDABLE_AIRFARE, REFUNDABLE_AIRFARE, REASON_CODE_JUSTIFICATIONS, PASSENGERS_OF_SIZE, OUT_OF_STATE_APPROVAL, INTERNATIONAL_AIRFARE, CHECKED_BAGGAGE, AIRFARE_REIMBURSEMENT_CLAIMS, PRIVATELY_OWNED_AIRCRAFT, AGENCY_RENTED_AIRCRAFT, COMMERCIAL_CAR_RENTAL, PRIVATE_VEHICLE_USE, COST_COMPARISON_IN_LIEU, PARKING_AND_TOLLS, RAIL, OTHER_MODES>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): The decision
- `offer_id` (text): The bought or held offer's identifier, exactly as listed; empty when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `STATE_CONTRACT_FARE`, `CAPACITY_CONTROLLED_FARE_AVAILABLE`, `CAPACITY_CONTROLLED_SOLD_OUT`, `NON_REFUNDABLE_BELOW_CONTRACT_FARE`, `NON_REFUNDABLE_NOT_BELOW_CONTRACT_FARE`, `SOUTHWEST_IN_STATE_FARE`, `NON_CONTRACT_CARRIER_JUSTIFIED`, `REFUNDABLE_FARE_JUSTIFIED`, `DOMESTIC_SHORT_NOTICE_JUSTIFIED`, `INTERNATIONAL_SHORT_NOTICE_JUSTIFIED`, `UNUSED_TICKET_CREDIT_APPLIED`, `EXTRA_SEAT_APPROVED`, `CONTRACT_FARE_NOT_FOR_PERSONAL_TRAVEL`, `COMMUTING_NOT_REIMBURSABLE`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `SAME_CLASS_AS_CUSTOMER`, `CANDIDATE_TRIP_NOT_COVERED`, `DENIED_BOARDING_NOT_ALLOWED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERVISOR`, `APPOINTING_AUTHORITY`, `RESOURCE_AND_INNOVATION_DIVISION`, `PROGRAM_TRAVEL_COORDINATOR`, `DIRECTOR`, `GOVERNORS_OFFICE`, `STATE_CONTROLLERS_OFFICE`, `ACCOUNTING`, `TRAVEL_AGENCY`, `GENERAL_SERVICES`, `CHIEF_FINANCIAL_OFFICER`, `VICE_PRESIDENT`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `TRANSPORTATION_GENERAL`, `THIRD_PARTY_VENDORS`, `CHOOSING_MODE`, `EMPLOYEE_RESPONSIBILITY`, `SUPERVISOR_RESPONSIBILITY`, `COMMERCIAL_AIR_TRAVEL`, `NON_REFUNDABLE_AIRFARE`, `REFUNDABLE_AIRFARE`, `REASON_CODE_JUSTIFICATIONS`, `PASSENGERS_OF_SIZE`, `OUT_OF_STATE_APPROVAL`, `INTERNATIONAL_AIRFARE`, `CHECKED_BAGGAGE`, `AIRFARE_REIMBURSEMENT_CLAIMS`, `PRIVATELY_OWNED_AIRCRAFT`, `AGENCY_RENTED_AIRCRAFT`, `COMMERCIAL_CAR_RENTAL`, `PRIVATE_VEHICLE_USE`, `COST_COMPARISON_IN_LIEU`, `PARKING_AND_TOLLS`, `RAIL`, `OTHER_MODES`): The handbook section the decision rests on
