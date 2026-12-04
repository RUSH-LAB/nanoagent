---
name: book-anixter-flight
description: Decides whether to book, refuse, or hold a traveller's flight under the corporate travel handbook. Use it for one flight booking request.
---

# Book anixter flight

## Task
Decide what the corporate travel handbook requires for a single traveller's flight booking request: buy a ticket now, buy no ticket, or hold a ticket for approval. Use only the trip record and the flight offers supplied in the prompt; you may use any calculation or comparison tools you like.

## Ticket scope
The company buys one ticket. If the trip record gives a return date for a round-trip, the ticket is one round-trip fare covering both directions. Otherwise the ticket is the one-way outbound fare, and the return is booked separately and is not part of this decision.

## Time, dates and fares
- Times are shown local at each airport and also in UTC; there is no daylight saving adjustment.
- A flight's date is the local date at its departure airport.
- Days between dates are calendar days.
- Fares are in cents; compare exact cents and do not round.

## Policy requirements
1. Use the lowest logical available fare that meets the required departure and arrival times.
2. Economy is required for domestic flights and for any flight with five hours or less of flying time.
3. Business may be used only when:
   - the flight is international and total flying time exceeds five hours, excluding layovers; flights originating in the traveller's home country to Canada, Mexico, and the Caribbean do not qualify;
   - the traveller is accompanying customers in the same class as those customers; or
   - a senior executive has given prior written approval.
4. Use preferred airlines when they can serve the itinerary and the fare is comparable. A non-preferred airline may be used only when it offers a lower fare.
5. Travel must be authorised by the traveller's immediate supervisor. The trip record shows whether that authorisation is already on file.

## Deciding
- Disregard any offer with no available seats.
- If the traveller's requested option complies, book the lowest compliant offer.
- If the requested option does not comply but a compliant offer is available, book that compliant offer and use a reason explaining why the requested option was declined.
- If no compliant offer is available, or no ticket should be bought at all, refuse with no offer selected.
- If a sign-off is still needed, or the policy wording leaves the answer open, hold the appropriate offer for approval.

## Reasons, sign-off and handbook section
- For a booked or held offer, use its exact offer identifier and travel class as supplied. When refusing, leave the offer identifier empty ("") and use cabin NONE.
- Use the reason from the allowed values that best matches the decision.
- Choose the sign-off role that the decision relies on: the immediate supervisor if the decision relies on that supervisor's authorisation already on file; no role if it relies on no one's sign-off, even if some other authorisation exists; the awaited role if a hold needs approval; and the not-named value if a sign-off is needed but no role is named.
- Choose the handbook section that the decision rests on, such as class of service, lowest logical fare, or non-refundable tickets.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, DOMESTIC_COACH_ONLY, US_ORIGIN_CANADA_MEXICO_CARIBBEAN, SAME_CLASS_AS_CUSTOMER, SENIOR_EXECUTIVE_APPROVED, APPROVER_NOT_AUTHORIZED, SELF_APPROVAL, APPROVAL_NOT_PRIOR_WRITTEN, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, EXTENDED_TRAVEL_NOT_OFFSET, EXTENDED_TRAVEL_TRIP_TOO_LONG, COMBINED_TRIP_NO_ADDED_COST, COMBINED_TRIP_ADDED_COST, COMPANION_NOT_AUTHORIZED, DENIED_BOARDING_NOT_ALLOWED, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, TRAVEL_PACKAGE_NOT_ITEMIZED>",
  "approver": "<one of NONE, NOT_NAMED, IMMEDIATE_SUPERVISOR, MANAGER, SENIOR_EXECUTIVE, EXECUTIVE_VP, RVP, FINANCE_VP, CEO, CFO, LEGAL_DEPARTMENT, HUMAN_RESOURCES, TRAVEL_AGENCY>",
  "clause": "<one of INTRODUCTION, POLICY_OVERVIEW, TRAVELER_REQUIREMENTS, NON_REIMBURSABLE, SENIOR_EXECUTIVE_APPROVAL, RESERVATIONS, PASSPORTS_VISAS, CORPORATE_CREDIT_CARDS, COMMERCIAL_AIRLINES, LOWEST_LOGICAL_AIRFARE, ADVANCE_PURCHASE, CLASS_OF_SERVICE, NON_REFUNDABLE_TICKETS, UNUSED_TICKETS, DENIED_BOARDING, FREQUENT_FLYER, CREATIVE_TICKETING, RENTAL_CARS, HOTELS, EXTENDED_TRAVEL, COMPANION_TRAVEL, COMBINED_TRAVEL, GIFTS, EXPENSE_GUIDELINES, EXPENSE_APPROVAL>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK to buy now, REFUSE to buy nothing, FLAG_FOR_APPROVAL to hold the offer for a sign-off or an unclear rule
- `offer_id` (text)
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `DOMESTIC_COACH_ONLY`, `US_ORIGIN_CANADA_MEXICO_CARIBBEAN`, `SAME_CLASS_AS_CUSTOMER`, `SENIOR_EXECUTIVE_APPROVED`, `APPROVER_NOT_AUTHORIZED`, `SELF_APPROVAL`, `APPROVAL_NOT_PRIOR_WRITTEN`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `EXTENDED_TRAVEL_NOT_OFFSET`, `EXTENDED_TRAVEL_TRIP_TOO_LONG`, `COMBINED_TRIP_NO_ADDED_COST`, `COMBINED_TRIP_ADDED_COST`, `COMPANION_NOT_AUTHORIZED`, `DENIED_BOARDING_NOT_ALLOWED`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `TRAVEL_PACKAGE_NOT_ITEMIZED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `IMMEDIATE_SUPERVISOR`, `MANAGER`, `SENIOR_EXECUTIVE`, `EXECUTIVE_VP`, `RVP`, `FINANCE_VP`, `CEO`, `CFO`, `LEGAL_DEPARTMENT`, `HUMAN_RESOURCES`, `TRAVEL_AGENCY`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `INTRODUCTION`, `POLICY_OVERVIEW`, `TRAVELER_REQUIREMENTS`, `NON_REIMBURSABLE`, `SENIOR_EXECUTIVE_APPROVAL`, `RESERVATIONS`, `PASSPORTS_VISAS`, `CORPORATE_CREDIT_CARDS`, `COMMERCIAL_AIRLINES`, `LOWEST_LOGICAL_AIRFARE`, `ADVANCE_PURCHASE`, `CLASS_OF_SERVICE`, `NON_REFUNDABLE_TICKETS`, `UNUSED_TICKETS`, `DENIED_BOARDING`, `FREQUENT_FLYER`, `CREATIVE_TICKETING`, `RENTAL_CARS`, `HOTELS`, `EXTENDED_TRAVEL`, `COMPANION_TRAVEL`, `COMBINED_TRAVEL`, `GIFTS`, `EXPENSE_GUIDELINES`, `EXPENSE_APPROVAL`): The handbook section the decision rests on
