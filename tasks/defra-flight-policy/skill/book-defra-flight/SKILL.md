---
name: book-defra-flight
description: Decide which flight to book, hold or refuse for a Defra traveller under the department's Staff Expense (Travel & Subsistence) Policy.
---

# Booking a flight under Defra's travel policy

Each request is one traveller and one one-way ticket. You have the travel coordinator's message, which passes on the traveller's request and what is on file, and the booking tool's search (`search_results.csv`). You decide whether to **book** a flight now, **hold** one until someone signs it off, or **refuse**, buying no ticket.

## What the message tells you

From the message take: the route and date; when the traveller's business at the destination begins (local time there); what the trip is for; the cabin they ask for; whether they go straight from the plane into official work; whether an occupational health or doctor's letter on file says they need a better seat; whether they feel unsafe and cannot reach their manager or anyone to approve; and the sign-offs: who approved what (flying on this trip, a business-class seat, an exception to the policy), and whether it was given, refused or is still awaited. Treat the date as fixed unless the traveller says it can move. Nothing on file that the message does not mention is on file.

## The search results

`search_results.csv` has one row per flight; an option with a connection has a row for each flight, with the same `Option`. `Fare (GBP)` is the option's whole fare, `Availability` is `Available` or `Sold out`, `Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time.

- The cheapest option is the one with the lowest fare; if several share it, any of them will do.
- A sold-out option is never booked or held, and never counted.
- An option is practical only if its last flight lands no later than the traveller's business begins. "The lowest practical fare" is the cheapest practical option of the cabin.
- The journey's length is a nonstop's `Duration`. A journey with a connection can be measured two ways, by its flights' durations added up or by the time from the first departure to the last arrival, ground time included; if the two fall on different sides of a limit below, the policy is unclear for it. Never count time getting to or from an airport.

## The rules, in order

1. **Personal trips.** Only official business is covered: a personal trip (a holiday, a family event) is refused, even if the traveller will take their laptop.
2. **Flights within mainland Great Britain** (between airports in England, Wales and Scotland) are not permitted unless a director has granted an exception. If the director refused the exception, refuse: rail is the preferred means. With the exception granted, book the lowest practical economy fare.
3. **Feeling unsafe.** When the traveller feels unsafe and cannot reach their manager or any approver, approval can be obtained afterwards: book the economy flight that leaves first (compare departure times, allowing for time zones), whatever it costs.
4. **Approval to fly.** All air travel needs the manager's prior approval; it is in the sign-offs.
5. **First class is banned.** A traveller asking for first class is treated as asking for business class. The one exception is overseas (the origin is not in Great Britain): when the route has no business cabin and the booking agent reports that the airline's first class is really a business-class cabin, the airline's first class counts as business class under the rules below.
6. **The class by the length of the journey.**
   - **Less than 5 hours** (under 300 minutes): economy only, whatever was asked for.
   - **Exactly 5 hours**: it is not "less than 5 hours", but the policy does not say whether "between 5 hours and 10 hours" includes 5 hours. If one of the three cases below holds, the answer is unclear: hold the cheapest business fare.
   - **Between 5 and 10 hours**, 10 hours itself included (it is not "over 10 hours"): business class may be bought only when one of these cases holds: no economy or premium economy seat is left and the date cannot move; the traveller works immediately on arrival; or a health letter is on file. Then book the cheapest business fare. Otherwise economy. A manager's yes to business class "if the policy allows it" does not change this.
   - **Over 10 hours** (more than 600 minutes): business class may be bought with the manager's approval of business class. Given: book the cheapest business fare. Asked for and still awaited: hold the cheapest business fare for it.
   - A journey whose two measures straddle 5 hours, when one of the three cases holds: unclear, so hold the cheapest business fare.
7. **Everything else is economy:** book the lowest practical economy fare. Someone asking for economy whose economy seats are all sold out on a 5 to 10 hour journey with a fixed date gets the cheapest business fare instead.

## Output format

End your reply with the decision, `book`, `hold` or `refuse`, and the offer you book or hold, between `<answer>` and `</answer>`:

```
<answer>
Decision: book
Offer: <offer_id>
</answer>
```

For a refusal, leave out the `Offer:` line:

```
<answer>
Decision: refuse
</answer>
```
