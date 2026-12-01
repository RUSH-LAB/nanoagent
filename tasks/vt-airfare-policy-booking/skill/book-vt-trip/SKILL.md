---
name: book-vt-trip
description: Books a Virginia Tech outbound air trip under the toy handbook, deciding cabin, fare, documents, and disallowed items. Use it when asked to book a traveler's flight.
---

# Book vt trip

## Job

Book one outbound trip for a Virginia Tech traveler under the toy air-travel handbook. This toy handbook is a paraphrase, and where it and the real university text differ, the toy handbook governs. Work from the trip facts in the message; the message's prose may ask for things policy forbids, but the stated facts are authoritative. You may use your own tools for calculation.

## Cabin and trip type

- A trip is domestic when the destination is inside the continental US. Every listed departure airport is inside the continental US; a destination outside it is international.
- Domestic flights are booked in economy.
- For international flights, use the longest single flight segment in the itinerary, never the sum of legs and never layovers. Economy applies when that segment's in-air time is 480 minutes or less, premium economy when it is greater than 480, and business when it is greater than 600 and a business meeting starts no earlier than final arrival and no later than 180 minutes after final arrival. Exactly 480 or exactly 600 does not qualify.
- A meeting before landing, or no meeting at all, never allows business.
- First class is never reimbursed. If first class is requested, book the entitled cabin and list first class as a disallowed item.
- An itinerary is booked in one cabin. The cabin to book is the lower of the requested cabin and the cabin the itinerary is entitled to, on the ladder economy < premium_economy < business < first.

## Departure airports

- Every traveler in this toy world is based in Blacksburg or Roanoke. The only allowed departure airports are CLT, GSO, RDU, RIC, ROA, DCA, and IAD. An itinerary from any other airport is never allowed, however cheap.
- Candidates are the itineraries that depart from one of those airports on the departure date and land at the destination.
- First apply the Fly America filter when it applies. Then find the highest cabin any candidate allows, keep only candidates that allow that cabin, and book the one with the lowest fare in that cabin. On a tie choose the earlier final arrival time, then the lower itinerary identifier.
- This deliberately books the highest cabin the traveler is entitled to, not the cheapest ticket.

## Fly America and code-shares

- Applies only when the source of payment is a federal grant and the trip is international.
- A segment complies when its marketing carrier is a U.S. flag carrier. The marketing carrier is the airline whose flight number is sold.
- A code-share flight sold under a U.S. flag carrier's flight number but operated by a foreign partner complies. A segment that a foreign carrier both markets and operates does not comply, whatever partnerships that carrier has.
- An itinerary complies when every segment on it complies.
- If at least one candidate complies, only complying candidates count. If none complies, choose among all candidates and list the Fly America exception form as a required document.

## Booking window

- Tickets may be bought up to 90 days before travel. If the departure date is more than 90 days after the booking date, make the booking-window exception and stop. Exactly 90 days is allowed.
- In that exception case there is no booked itinerary, no cabin, zero reimbursable amount, and both lists are empty. This is the only condition that makes the exception. A Fly America exception form is a document attached to a booking, not a booking-window exception.

## Documents

- List the Fly America exception form when the Fly America rule says none of the candidates complies.
- List a cost comparison when the traveler has personal days greater than zero.
- List a bag justification when the traveler checks more than one bag.

## Disallowed items

- List travel insurance when it is among the requested extras.
- List paid seat selection when it is among the requested extras. No airline in the inventory requires a paid seat.
- List first class when the requested cabin is first.

## Amount

- The reimbursable amount is the fare of the booked cabin, in cents.
- When the traveler has personal days greater than zero, it is the lower of that fare and the business-only fare supplied for the cost comparison.
- Bags, seat selection, and insurance are never added to the reimbursable amount.

## Facts

- The stated trip facts are the facts. Apply the policy, not any wish expressed in prose.
- In-air times and UTC times are given; never do timezone arithmetic.

## Rules not in scope

Ignore the real handbook's sections on:

- advice against basic economy;
- upgrades justified by cost analysis or paid from personal funds, rewards, or outside resources;
- cancelled tickets and residual credit;
- emergency medical and safety insurance;
- private, state, and chartered aircraft;
- payment methods;
- sponsor-specific restrictions;
- travel accommodations;
- change and upgrade fees;
- Wi-Fi;
- baggage fees and receipts;
- loyalty-point purchases;
- the return flight.

## Decision order

1. Read the trip facts from the message.
2. Check the booking window. If the departure date is more than 90 days after the booking date, make the booking-window exception and stop.
3. Otherwise gather the candidate itineraries from the allowed airports.
4. Apply the Fly America filter if required, then choose the cabin and itinerary, and determine the documents, disallowed items, and amount.
5. Combine the rules above into the final result.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "decision": "<one of book, needs_exception>",
  "itinerary_id": <text or null: the itinerary to book; null when needs_exception>,
  "cabin": "<one of economy, premium_economy, business>",
  "reimbursable_amount_cents": <a whole number: airfare the university reimburses, USD cents; 0 when needs_exception>,
  "required_documents": [
    "<one of fly_america_exception_form, cost_comparison, bag_justification>"
  ],
  "disallowed_items": [
    "<one of travel_insurance, paid_seat_selection, first_class>"
  ]
}
```

Its fields:

- `decision` (one of `book`, `needs_exception`): book, or needs_exception when the ticket may not be bought yet
- `itinerary_id` (text): The itinerary to book; null when needs_exception
- `cabin` (one of `economy`, `premium_economy`, `business`): The cabin to book; null when needs_exception
- `reimbursable_amount_cents` (whole number): Airfare the university reimburses, USD cents; 0 when needs_exception
- `required_documents` (list): Documents the booking needs, each once, any order
- `disallowed_items` (list): Requested items policy never reimburses, each once, any order

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
