---
name: book-uiowa-flight
description: Decides whether a university books, refuses or holds one traveller's flight under its travel manual. Use when asked to handle a university flight booking request.
---

# Book uiowa flight

Decide whether a public university should book, refuse, or flag for approval a single traveller’s flight request, based on the university’s travel manual and the available flight offers. Use this whenever a traveller asks for a ticket for business travel.

## Input Data

You receive a trip record and a set of flight offers for the exact route and travel date.

- The trip record states the traveller’s request, the origin and destination airports, the travel date, whether a return date is given (making it a round‑trip ticket), any documented medical needs, any pre‑approved sign‑offs already on file, and other relevant context.
- Each flight offer gives an identifier, airline, cabin class (economy, premium economy, business, first), fare in cents, seat availability, and flight times.

All fares are in cents. Flight times are shown local at each airport and in UTC; the flight’s date is the local departure date. Days between dates are calendar days.

## General Rules from the Travel Manual

- Only coach (economy) class is ordinarily allowable for university business travel.
- Upgrades to a higher cabin (premium economy, business, or first) are permitted only at no additional cost to the university, such as through frequent‑flier miles or coupons.
- A higher cabin may be charged to the university only in one of these cases:
  - documented medical reasons,
  - contractual agreements (for example, a speaker),
  - or situations approved in advance by the Travel department.
- Travellers are expected to obtain the lowest available fare that reasonably meets business needs.
- Out‑of‑state and international trips must be approved through the university’s workflow before departure, and no one may approve their own trip.
- An offer with no seats available cannot be bought.

## Decision Process

Proceed in this order.

1. **Check Required Approval**  
   If the trip is out‑of‑state or international and the trip record does not already include a sign‑off from the appropriate role (other than the traveller themselves), the decision is to flag for approval. The purchase must wait for that sign‑off. If the manual names the role, use that role; otherwise the role is not named. The governing clause is the one covering approval requirements.

2. **Determine Ticket Type**  
   If the trip record includes a return date, the request is for a round‑trip ticket. Otherwise it is a one‑way outbound ticket only. The return of a separate trip is not part of this decision.

3. **Evaluate the Cabin Request**  
   - If the traveller asked for **economy**, move directly to selecting the lowest fare.
   - If the traveller asked for a **higher cabin** (premium economy, business, or first):
     - If a documented medical reason exists (such as a doctor’s letter on file) that justifies a seat with more recline or other features, and a suitable higher‑cabin offer is available, book it. The reason code should reflect the medical need.
     - If the higher cabin is available at no extra cost to the university (e.g., via miles or coupon), book it. The reason code should reflect a no‑cost upgrade.
     - If a contractual agreement allows the higher cabin (e.g., the traveller is a speaker), book it with the reason code for that agreement.
     - If none of these apply, the higher cabin is not allowed. Look for an economy offer. If one exists, you may book it even though the traveller asked for the higher cabin; the reason code must state that the upgrade is not eligible or that only coach is allowed. If no economy offer exists, go to step 5.

4. **Select the Lowest Compliant Fare**  
   Among the offers that satisfy the required cabin (economy unless a higher cabin is justified above), choose the one with the lowest fare. If two offers share the lowest fare, prefer the one with fewer stops or an earlier departure, but do not depart from the lowest fare unless a different offer is clearly more reasonable (for example, a nonstop over a connection) and the fare difference is small. If you book any offer other than the absolute lowest, the reason code must explain why. If you book exactly what the traveller asked for and it is the lowest fare, the reason code reflects the lowest‑fare rule.

5. **No Compliant Offer**  
   If there is no offer that meets the required cabin and has seats available, and policy does not allow an upgrade, the university cannot buy a ticket. If the traveller requested a disallowed cabin and no economy alternative exists, refuse with a reason code indicating no compliant offer. If the problem is a missing approval or ambiguous policy, flag for approval instead with the appropriate reason code.

6. **Decision Type**  
   - **Book** when the university buys a ticket now. Choose the specific offer and its cabin.
   - **Refuse** when the university buys no ticket at all. No offer is selected.
   - **Flag for approval** when the purchase must wait for someone’s sign‑off or the manual leaves the answer open. Choose the offer to hold and its cabin.

## Selecting Codes

- Use the single reason code that best explains the decision, from the closed list provided.
- Use the approver role only when this decision relies on a sign‑off (whether already on file or still awaited). If no sign‑off is relevant, use `none`. If one is needed but no role is named, use `not named`.
- Use the manual section that most directly governs the decision, such as the one covering class of service, airfare, or approval requirements.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of BOOK, REFUSE, FLAG_FOR_APPROVAL>",
  "offer_id": "<string>",
  "cabin": "<one of ECONOMY, PREMIUM_ECONOMY, BUSINESS, FIRST, NONE>",
  "reason_code": "<one of LOWEST_FARE, UPGRADE_NOT_ELIGIBLE, CLIENT_REIMBURSABLE, UPGRADE_WITHIN_FARE_MARGIN, MEDICAL_NEED, COST_SAVINGS, NO_ECONOMY_SEATS_URGENT, TRAVELER_PAYS_UPGRADE, LONG_FLIGHT_APPROVED, LONG_FLIGHT_CONDITION_NOT_MET, PREMIUM_ECONOMY_ALLOWED, UPGRADE_COST_NOT_NOMINAL, ALTERNATE_ROUTE_WITHIN_MARGIN, ALTERNATE_ROUTE_TOO_EXPENSIVE, LOYALTY_PROGRAM_PREFERENCE, COMPANION_NOT_COVERED, PERSONAL_TRAVEL_NOT_COVERED, OUTSIDE_POLICY_SCOPE, NO_COMPLIANT_OFFER, APPROVAL_REQUIRED, UNCLEAR_POLICY_TEXT, ADVANCE_PURCHASE_TOO_LATE, DISTANCE_BELOW_MINIMUM, DRIVING_EXPECTED, RAIL_PREFERRED, REFUNDABLE_FARE_NOT_ALLOWED, PREFERRED_CARRIER_REQUIRED, CONNECTION_TOO_LONG, OVERNIGHT_STOP_REQUIRED, NATIONAL_CARRIER_REQUIRED, SENIOR_ROLE_ENTITLEMENT, INTERNATIONAL_LONG_FLIGHT, TRAVELLER_LIMIT_PER_FLIGHT, COACH_ONLY, UPGRADE_AT_NO_COST, UPGRADE_ADDS_COST, CONTRACTUAL_AGREEMENT, TRAVEL_OFFICE_APPROVAL, PERSONAL_LEG_SELF_PAID, SELF_APPROVAL_NOT_ALLOWED, WEEKEND_TRAVEL_HOME, WEEKEND_TRIP_NOT_EARNED, NEXT_OF_KIN_TRAVEL, FLY_AMERICA_US_CARRIER_REQUIRED, OPEN_SKIES_AGREEMENT, CREATIVE_TICKETING, DENIED_BOARDING_NOT_ALLOWED, CHANCELLOR_WRITTEN_AUTHORIZATION, DOUBLE_BOOKING_PROHIBITED, PRIVATE_AIRCRAFT_NOT_APPROVED, SAME_CLASS_AS_CUSTOMER>",
  "approver": "<one of NONE, NOT_NAMED, SUPERIOR, DEPARTMENT_CHAIR, DEAN, VICE_PRESIDENT, TRAVEL_DEPARTMENT, PROVOST, CONTROLLER, CHIEF_FINANCIAL_OFFICER, RISK_MANAGER>",
  "clause": "<one of INTRODUCTION, PROTRAV, FORMS, BEFORE_THE_TRIP, AIRFARE, CLASS_OF_SERVICE, AIRLINE_DISCOUNTS, PREFERRED_AGENCIES, AIRFARE_PAYMENT, HOTEL_DEPOSITS, CONFERENCE_REGISTRATION, CASH_ADVANCES, DURING_THE_TRIP, MILEAGE, LOCAL_MILEAGE, RENTAL_CARS, HOTELS, MEAL_GUIDELINES, NON_ALLOWABLE, PROCUREMENT_CARD, FOREIGN_TRAVEL, APPROVER_RESPONSIBILITY, TRAVEL_OFFICE_DIRECTORY>"
}
```

Its fields:

- `decision` (one of `BOOK`, `REFUSE`, `FLAG_FOR_APPROVAL`): BOOK to buy the ticket now, REFUSE to buy no ticket, FLAG_FOR_APPROVAL to hold the offer until a sign-off or a clarification
- `offer_id` (text): the chosen offer's identifier exactly as listed; empty text when refusing
- `cabin` (one of `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS`, `FIRST`, `NONE`): That offer's cabin; NONE when refusing
- `reason_code` (one of `LOWEST_FARE`, `UPGRADE_NOT_ELIGIBLE`, `CLIENT_REIMBURSABLE`, `UPGRADE_WITHIN_FARE_MARGIN`, `MEDICAL_NEED`, `COST_SAVINGS`, `NO_ECONOMY_SEATS_URGENT`, `TRAVELER_PAYS_UPGRADE`, `LONG_FLIGHT_APPROVED`, `LONG_FLIGHT_CONDITION_NOT_MET`, `PREMIUM_ECONOMY_ALLOWED`, `UPGRADE_COST_NOT_NOMINAL`, `ALTERNATE_ROUTE_WITHIN_MARGIN`, `ALTERNATE_ROUTE_TOO_EXPENSIVE`, `LOYALTY_PROGRAM_PREFERENCE`, `COMPANION_NOT_COVERED`, `PERSONAL_TRAVEL_NOT_COVERED`, `OUTSIDE_POLICY_SCOPE`, `NO_COMPLIANT_OFFER`, `APPROVAL_REQUIRED`, `UNCLEAR_POLICY_TEXT`, `ADVANCE_PURCHASE_TOO_LATE`, `DISTANCE_BELOW_MINIMUM`, `DRIVING_EXPECTED`, `RAIL_PREFERRED`, `REFUNDABLE_FARE_NOT_ALLOWED`, `PREFERRED_CARRIER_REQUIRED`, `CONNECTION_TOO_LONG`, `OVERNIGHT_STOP_REQUIRED`, `NATIONAL_CARRIER_REQUIRED`, `SENIOR_ROLE_ENTITLEMENT`, `INTERNATIONAL_LONG_FLIGHT`, `TRAVELLER_LIMIT_PER_FLIGHT`, `COACH_ONLY`, `UPGRADE_AT_NO_COST`, `UPGRADE_ADDS_COST`, `CONTRACTUAL_AGREEMENT`, `TRAVEL_OFFICE_APPROVAL`, `PERSONAL_LEG_SELF_PAID`, `SELF_APPROVAL_NOT_ALLOWED`, `WEEKEND_TRAVEL_HOME`, `WEEKEND_TRIP_NOT_EARNED`, `NEXT_OF_KIN_TRAVEL`, `FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`, `CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`, `SAME_CLASS_AS_CUSTOMER`): Why, from the closed list
- `approver` (one of `NONE`, `NOT_NAMED`, `SUPERIOR`, `DEPARTMENT_CHAIR`, `DEAN`, `VICE_PRESIDENT`, `TRAVEL_DEPARTMENT`, `PROVOST`, `CONTROLLER`, `CHIEF_FINANCIAL_OFFICER`, `RISK_MANAGER`): The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED when a sign-off is needed but the handbook names no role
- `clause` (one of `INTRODUCTION`, `PROTRAV`, `FORMS`, `BEFORE_THE_TRIP`, `AIRFARE`, `CLASS_OF_SERVICE`, `AIRLINE_DISCOUNTS`, `PREFERRED_AGENCIES`, `AIRFARE_PAYMENT`, `HOTEL_DEPOSITS`, `CONFERENCE_REGISTRATION`, `CASH_ADVANCES`, `DURING_THE_TRIP`, `MILEAGE`, `LOCAL_MILEAGE`, `RENTAL_CARS`, `HOTELS`, `MEAL_GUIDELINES`, `NON_ALLOWABLE`, `PROCUREMENT_CARD`, `FOREIGN_TRAVEL`, `APPROVER_RESPONSIBILITY`, `TRAVEL_OFFICE_DIRECTORY`): The handbook section the decision rests on
