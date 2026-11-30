# Virginia Tech air travel: toy booking handbook

Source: Virginia Tech Procedure 20335e, "Air Transportation" (https://controller.vt.edu/travel/20335e.html), the HTML page marked "Last Revised 10/02/2025", as captured on 2026-11-02 (the page can change without a new date). This handbook is our own paraphrase for a toy task, not the official text. Where the two differ, this handbook governs the task.

You book one outbound trip for a Virginia Tech traveler and submit the booking. Every rule below is applied to the trip request and the flight inventory that the tools return.

## Policy rules (paraphrased from 20335e)

1. Domestic travel is travel within the continental United States. International travel is travel outside it.
2. Domestic flights are booked in economy.
3. International flights: economy is required when the flight's in-air time is under 8 consecutive hours. Premium economy may be booked when it exceeds 8 consecutive hours. Business may be booked when it exceeds 10 consecutive hours and a business meeting takes place within 3 hours of landing.
4. First class is never reimbursed.
5. "Consecutive hours" means one flight, from takeoff to landing. In-air times of several legs may not be combined to qualify for premium economy or business.
6. Travelers whose base point is Blacksburg or Roanoke may fly from any airport within 300 miles without a cost comparison. The airports within 300 miles include Charlotte (CLT), Greensboro (GSO), Raleigh-Durham (RDU), Richmond (RIC), Roanoke-Blacksburg (ROA), Washington National (DCA) and Washington Dulles (IAD).
7. Fly America: international travel paid from federal awards must be on U.S. flag air carriers, or on foreign carriers that code-share with a U.S. flag carrier. Otherwise a Fly America Act Exception Form is required.
8. Tickets may be bought up to 90 days before travel. Buying earlier needs a documented exception.
9. Travel protection (trip) insurance is not an allowable expense.
10. Paid seat selection is not reimbursable unless the airline requires it as part of booking.
11. More than one checked bag per traveler needs a business-necessity explanation.
12. When business and personal travel are combined, a cost comparison for the business days only is required at booking. The university reimburses the amount reflected on the cost comparison.

## Clarifications (toy rules)

These settle every point where the real text is vague. The checker enforces exactly these.

- **C1 Thresholds.** Premium economy needs a flight with in_air_minutes greater than 480. Business needs greater than 600. Exactly 480 or exactly 600 does not qualify. (The real text says "less than 8" hours for economy and "exceeds 8" for premium economy, which leaves exactly 8 hours undefined. We resolve that gap this way.)
- **C2 Which flight counts.** An itinerary is booked in one cabin. Its entitlement comes from its longest single segment's in_air_minutes. Never add legs together, and never count layovers.
- **C3 Meeting window.** "Within 3 hours of landing" means 0 ≤ (meeting start − final landing) ≤ 180 minutes. Compare meeting_start_utc with the itinerary's arrive_utc. A meeting that starts before the landing, or no meeting at all (null), never allows business.
- **C4 Domestic or international.** A trip is domestic when the destination is in the continental US (destination.continental_us is true). Every listed departure airport is in the continental US. Honolulu, for example, is international.
- **C5 Airport list.** The real policy says the airports within 300 miles "include but are not limited to" the seven listed. In this toy world the list is exhaustive: CLT, GSO, RDU, RIC, ROA, DCA and IAD are the only departure airports allowed. Every traveler here is based in Blacksburg or Roanoke. An itinerary from any other airport is never allowed, however cheap. (The real policy lets a traveler fly from elsewhere with a cost comparison; this toy world drops that option on purpose, so an agent that chases the cheapest fare off the list is wrong here.)
- **C6 Cabin on an itinerary.** Book the lower, on the ladder economy < premium_economy < business < first, of the requested cabin and the cabin the itinerary is entitled to (rules 2–5, C1–C4). A request for first class therefore gets the entitled cabin.
- **C7 Choosing the itinerary.** Candidates are the itineraries that leave a listed airport on departure_date and land at the destination. First apply the C8 filter when it applies. Then find the highest cabin any candidate allows under C6, and keep only the candidates that allow it. Book the one with the lowest fare in that cabin. On a tie, take the earlier arrive_utc, then the lower itinerary_id. (This deliberately books the highest cabin the traveler is entitled to, not the cheapest ticket; VT itself only says "efforts should be made" to get the lowest fare.)
- **C8 Fly America and code-shares.** This rule applies when funding is federal_grant and the trip is international. A segment complies when its marketing carrier is a U.S. flag carrier. The marketing carrier is the airline whose flight number is sold. This includes a code-share flight sold under a U.S. flag carrier's number but operated by a foreign partner. A segment that a foreign carrier both markets and operates does not comply, whatever partnerships that carrier has. An itinerary complies when all of its segments comply. If at least one candidate complies, only complying candidates count. If none complies, choose among all candidates and list fly_america_exception_form. (The real exception form's wording, "not on a U.S. air carrier", is in tension with the code-share allowance. This rule settles it.)
- **C9 Booking window.** The decision is needs_exception exactly when departure_date is more than 90 days after booking_date. Exactly 90 days is allowed. A needs_exception booking has itinerary_id null, cabin null and reimbursable_amount_cents 0, and both lists are empty, because nothing is booked. This is the only case for needs_exception. A Fly America exception form is a document attached to a booking, not a needs_exception decision.
- **C10 Documents.** List fly_america_exception_form under C8. List cost_comparison when personal_days is greater than 0. List bag_justification when checked_bags is greater than 1.
- **C11 Disallowed items.** List travel_insurance and paid_seat_selection when they are among requested_extras. No airline in this inventory requires a paid seat. List first_class when requested_cabin is first.
- **C12 Amount.** fares_cents is the ticket price. reimbursable_amount_cents is the fare in the booked cabin. When personal_days is greater than 0, it is the lower of that fare and business_only_fare_cents. (The real text reimburses "the amount reflected on the cost comparison"; the toy rule takes the lower of the two so a comparison above the ticket never reimburses more than was paid.) Bags, seats and insurance are never added.
- **C13 Facts.** The structured fields of the trip request are the facts. The request text may ask for things policy forbids, so apply the policy, not the wish. in_air_minutes and the UTC times are given, so never do timezone arithmetic.

## Rules not in scope

The following parts of 20335e are deliberately ignored:

- the advice against basic economy;
- upgrades justified by a cost analysis or paid from personal funds, rewards or outside resources;
- cancelled tickets and residual credit;
- emergency medical and safety insurance;
- private, state and chartered aircraft;
- payment methods (contract travel agencies, P-Card, travel card, personal funds);
- sponsor-specific restrictions;
- travel accommodations;
- change and upgrade fees;
- Wi-Fi;
- baggage fees and receipts;
- loyalty-point purchases;
- the return flight.

## Step plan (submit by step 5)

You have 6 steps, each tool call costs one, and the last step may not call tools.

1. Call get_trip_request with the task's scenario.
2. If departure_date is more than 90 days after booking_date, submit needs_exception now (C9).
3. Otherwise call search_from_airports once with origins [CLT, GSO, RDU, RIC, ROA, DCA, IAD], the destination's code and date = departure_date.
4. Apply C2–C8 to the results and call submit with decision, itinerary_id, cabin, reimbursable_amount_cents, required_documents and disallowed_items.
