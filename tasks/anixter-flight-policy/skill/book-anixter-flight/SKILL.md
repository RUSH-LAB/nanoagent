---
name: book-anixter-flight
description: Decide whether to book, hold for approval or refuse one flight for an Anixter traveller under the company's travel policy, from the request and the booking tool's search results.
---

# Booking a flight under Anixter's travel policy

You decide one flight ticket under Anixter's Global Travel, Entertainment & Expense Policy (revised March 24, 2014): buy it now (**BOOK**), hold it until someone approves or decides (**HOLD**), or buy nothing (**REFUSE**). Use only what the request tells you (who flies, where, when and why, what they ask for, any sign-offs given) and the search results. Every request that reaches you already has the traveller's supervisor's OK for the trip itself.

## Reading the search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one fare: its airline, cabin, fare in US dollars, availability and refundability repeat on each of its rows, and `Direction` says whether a flight is on the way out or back. `Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time.

- The company buys one ticket: the one-way fare out, unless the trip has a return date, in which case it is one round-trip fare (an option whose return flights leave on that date).
- Compare fares exactly, to the cent. A flight's date is its local departure date; days between dates are calendar days.
- An option that is **Sold out** cannot be bought: it never counts, not as the lowest fare nor anywhere else.
- Only options from the trip's origin to where the traveller has to be count, unless a rule below says otherwise.
- **The lowest fare**: the cheapest economy option that can be bought. When several tie and some are on an airline the company has a negotiated agreement with (a preferred airline), take the preferred one. A non-preferred airline is used only when it is strictly cheaper.

## 1. Not business travel

A personal trip (a cancelled meeting, a family emergency the traveller flies to on their own account): **REFUSE**. The policy covers business travel only.

## 2. A non-employee (spouse, companion)

- No business purpose for them: **REFUSE**; companions not party to the business are not reimbursed.
- A business purpose, pre-approved in writing by a senior executive (an Executive Vice President reporting to the President and CEO): **BOOK** the lowest fare.
- A business purpose but no such approval yet: the travel agency issues no ticket for the individual without it: **HOLD** the lowest fare.

## 3. "Creative ticketing"

A hidden-city ticket (a cheaper ticket to a city beyond, getting off at the connection) is not allowed: **BOOK** the lowest fare to where the traveller actually has to be.

## 4. Staying later to get a cheaper fare (extended travel)

Extra hotel and meals for a later return are covered only when all three hold:

- the later stay is approved in advance by the traveller's manager;
- the airfare saving is larger than the added expense: the saving is the cheapest economy round trip back on the business return date minus the cheapest economy round trip back on the later date, and the added expense is the hotel and meals of the extra days;
- the trip as first planned is under six days, counting both the travel day and the business return day.

All hold: **BOOK** the cheapest economy round trip with the later return. Any fails: **BOOK** the cheapest economy round trip on the business dates.

## 5. Personal days added to a business trip (combined travel)

With the manager's approval: compare the cheapest economy round trip back on the day the traveller wants with the cheapest back on the business return date. Same price or cheaper: **BOOK** the later one (no additional cost to the company). Dearer: **BOOK** the business-dates round trip.

## 6. Class of service

Domestic flights (both airports in the country of the company unit that employs the traveller) and all flights of five hours (300 minutes) or less of flying time go in coach (economy). Business is allowed only when one of these holds:

- the trip is international and its total flying time (the durations of its flights out added together, ground time left out) exceeds 300 minutes; U.S.-originating flights to Canada, Mexico and the Caribbean do not qualify;
- the traveller is accompanying customers who fly business (the same class as the customer);
- a senior executive (an Executive Vice President reporting to the President and CEO) has given prior written approval. The traveller's own approval never counts, and nor does that of anyone reporting to neither the CEO nor the CFO.

How to decide a business request:

- Domestic, or the flights out total 300 minutes or less: coach: **BOOK** the lowest fare. If the traveller is flying with a customer who is in business, the coach rule and the same-class rule collide with no order given: **HOLD** both the cheapest business option and the lowest fare.
- A connection where each flight is 300 minutes or less but together they exceed 300 minutes, on an international trip: whether "a flight" means each flight or the whole trip is unclear: **HOLD** both the cheapest business option and the lowest fare.
- Otherwise, if any of the three conditions holds: **BOOK** the cheapest business option.
- Otherwise, if the written approval is from a Vice President reporting to the Chief Financial Officer: whether that is a senior executive is unclear: **HOLD** both the cheapest business option and the lowest fare.
- Otherwise: **BOOK** the lowest fare in coach.

## 7. Economy requests

An airline asked for to earn miles or status, when it is dearer: no higher airfare for frequent-flyer miles: **BOOK** the lowest fare. Any other economy request: **BOOK** the lowest fare.

## Output format

Explain briefly which rule decides it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then one `Offer: <Option>` line for each option booked or held (none for a refusal, two when you hold both a business option and the lowest fare, in either order), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: HOLD
Offer: AB12-CD34
Offer: EF56-GH78
</answer>
```
