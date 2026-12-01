---
name: book-mississippi-flight
description: 'Resolves a state-agency flight booking request: buy the cheapest compliant fare, refuse, or hold for approval. Use when asked what to do for a traveller''s trip.'
---

# Book mississippi flight

## What you are deciding

You are handling one traveller's flight booking request for a state agency. The message gives the request, the trip record, and the flight search results. Work out the one decision yourself, using a shell or Python as you like to compare offers.

The three possible decisions are:

- buy a ticket now;
- hold a ticket for approval;
- refuse to buy any ticket for this request.

## Ticket scope

The request is for one ticket.

- If the trip record gives a return date, the ticket is one round-trip fare.
- If it gives no return date, the ticket is the one-way outbound fare only. Any return trip is a separate booking and is not part of this decision.

## Offers to consider

Use the departure airport, destination airport, and travel date in the trip record.

If the trip record names an alternate departure airport or alternate travel day, include those offers too, but only when the travel manual allows them to be used.

Consider only offers that match the relevant trip scope: one-way offers for a one-way ticket, round-trip offers when a return date is present.

## What makes an offer compliant

An offer is compliant only when:

- it covers the correct trip scope, airports, and travel day, including an allowed alternate if one is named;
- it is in the cabin class the traveller is allowed or requested to book, normally economy;
- it has seats available;
- it arrives no later than any latest-arrival deadline in the trip record;
- it meets any other conditions in the trip record or the travel manual, such as a nonstop preference, advance-purchase rule, or permitted carrier.

## Decision rules

- Choose buy now when the state can buy a compliant ticket now. Choose the lowest logical fare that satisfies the mission.
- Choose hold for approval when the ticket could otherwise be booked but must wait for a required sign-off that is not already on file or is still awaited, or when the manual's wording leaves the answer open. For the offer to hold, choose it the same way you would choose an offer to buy.
- Choose refuse when no compliant offer exists, or when the trip is outside what the organisation will pay for.

The manual requires prior written approval from the department head for an employee's attendance at any convention, association or meeting. If such approval is required and it is not already on file, choose hold for approval rather than buy now.

## Choosing the fare

Compare fares exactly as given in the data, in the minor unit of the currency (the cent value). Choose the cheapest compliant offer.

If two compliant offers have the same fare, apply any preference stated in the travel manual, such as fewer stops, nonstop, or earlier arrival. If they still tie, choose the offer listed first in the search results.

## Money, times, and dates

- Fares are integers in the minor unit of the currency. Compare them exactly and do not round.
- Times are shown local at each airport and also in UTC. There is no daylight-saving adjustment.
- A flight's date is the local date at the airport it leaves from.
- Day differences are calendar days.
- A latest-arrival deadline is local time at the destination airport.

## Reason code, approver, and manual section

For every decision, use the exact values from the closed lists supplied with the answer schema.

- The reason code must explain the decision. When you book something other than what the traveller asked for, it must explain why the traveller's requested option is not the one booked.
- The approver is the role whose sign-off this decision relies on. Use "none" when no one's sign-off is relied on. Use "not named" if a sign-off is needed but no role is named. If a required sign-off is not on file or is awaited, choose hold for approval; if it is already on file, the ticket does not wait for that sign-off.
- The manual section is the section the decision rests on. Choose the most specific section from the supplied list that supports the decision.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, EWAIVER_APPROVED, WAIVER_NOT_ON_FILE, LOCAL_AIRPORT_REQUIRED, OTHER_AIRPORT_MORE_ECONOMICAL, EARLIER_DAY_SAVES, FEWEST_STOPS, ARRIVES_TOO_LATE, FREE_TICKET_MUST_BE_USED, INTERNATIONAL_TRAVEL_APPROVED, DOMESTIC_TRAVEL, UNIVERSITY_WAIVER_PROCESS, OFFICER_OF_THE_STATE, LEAVE_DAYS_NO_EXTRA_COST, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, EXTENDED_TRAVEL_SAVINGS, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, CANDIDATE_TRIP_NOT_COVERED>",
  "approver": "<one of NONE, NOT_NAMED, AGENCY_HEAD, DEPARTMENT_HEAD, EXECUTIVE_DIRECTOR, STATE_TRAVEL_OFFICE, DFA, UNIVERSITY_TRAVEL_OFFICE, TRAVEL_COORDINATOR, SUPERVISOR, CHIEF_FINANCIAL_OFFICER, STATE_AUDITOR>",
  "clause": "<one of INTRODUCTION, DEFINITIONS, ADMINISTRATION, TRAVEL_REIMBURSEMENT, TRAVEL_ADVANCES, EWAIVER_REQUEST_FORM, TRAVEL_VOUCHER, TRAVEL_ROUTING, COMBINING_PERSONAL_TRAVEL, VEHICLE_TRAVEL, DRIVING_VERSUS_FLYING, PUBLIC_CARRIER, AIRLINE_GENERAL, FREQUENT_FLYER_AWARDS, AIRLINE_PENALTY_FARES, RESERVATION_CHANGES, TRAVEL_CARD, CONFERENCES, CONFERENCE_AIRLINES, CONFERENCE_HOTELS, INTERNATIONAL_TRAVEL, APPROVAL_FORMS, LODGING, LODGING_WITH_NON_EMPLOYEE, MEAL_ALLOWANCES, CONTRACT_TRAVEL_AGENCIES, OTHER_EXPENSES>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK buys the offer now, REFUSE buys no ticket, FLAG_FOR_APPROVAL holds the offer
- `offer_id` (text): The id of the offer bought or held; empty when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `EWAIVER_APPROVED`, `WAIVER_NOT_ON_FILE`, `LOCAL_AIRPORT_REQUIRED`, `OTHER_AIRPORT_MORE_ECONOMICAL`, `EARLIER_DAY_SAVES`, `FEWEST_STOPS`, `ARRIVES_TOO_LATE`, `FREE_TICKET_MUST_BE_USED`, `INTERNATIONAL_TRAVEL_APPROVED`, `DOMESTIC_TRAVEL`, `UNIVERSITY_WAIVER_PROCESS`, `OFFICER_OF_THE_STATE`, `LEAVE_DAYS_NO_EXTRA_COST`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `EXTENDED_TRAVEL_SAVINGS`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `CANDIDATE_TRIP_NOT_COVERED`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `AGENCY_HEAD`, `DEPARTMENT_HEAD`, `EXECUTIVE_DIRECTOR`, `STATE_TRAVEL_OFFICE`, `DFA`, `UNIVERSITY_TRAVEL_OFFICE`, `TRAVEL_COORDINATOR`, `SUPERVISOR`, `CHIEF_FINANCIAL_OFFICER`, `STATE_AUDITOR`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `INTRODUCTION`, `DEFINITIONS`, `ADMINISTRATION`, `TRAVEL_REIMBURSEMENT`, `TRAVEL_ADVANCES`, `EWAIVER_REQUEST_FORM`, `TRAVEL_VOUCHER`, `TRAVEL_ROUTING`, `COMBINING_PERSONAL_TRAVEL`, `VEHICLE_TRAVEL`, `DRIVING_VERSUS_FLYING`, `PUBLIC_CARRIER`, `AIRLINE_GENERAL`, `FREQUENT_FLYER_AWARDS`, `AIRLINE_PENALTY_FARES`, `RESERVATION_CHANGES`, `TRAVEL_CARD`, `CONFERENCES`, `CONFERENCE_AIRLINES`, `CONFERENCE_HOTELS`, `INTERNATIONAL_TRAVEL`, `APPROVAL_FORMS`, `LODGING`, `LODGING_WITH_NON_EMPLOYEE`, `MEAL_ALLOWANCES`, `CONTRACT_TRAVEL_AGENCIES`, `OTHER_EXPENSES`): The handbook section the decision rests on
