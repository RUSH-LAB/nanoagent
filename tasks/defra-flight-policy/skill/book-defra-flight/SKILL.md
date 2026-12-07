---
name: book-defra-flight
description: Decide which flight to book, hold or refuse for a Defra traveller under the department's Staff Expense (Travel & Subsistence) Policy.
---

# Booking a flight under Defra's travel policy

Each request is one traveller and one one-way ticket. You have the traveller's message, their trip as the travel system exports it (`trip.json`) and the booking tool's search (`offers.json`). You decide whether to **book** a flight now, **hold** one until someone signs it off, or **refuse**, buying no ticket.

## The trip record

It gives the `origin` and `destination` airports (with their `country`), the `travel_date`, `business_starts` (when the traveller's business begins, local time at the destination), the `purpose` and its kind (`purpose_kind`), and the sign-offs asked for on this trip (`sign_offs`: who, about what, and whether it was `GIVEN`, `REFUSED` or is still `AWAITED`). `health_letter_on_file` is true when an occupational health or doctor's letter says the traveller needs a better seat. `first_is_business_grade` is true when the booking agent reports that what the airlines sell as first class on this route is really a business-class cabin.

From the traveller's message take the cabin they ask for, whether they go straight from the plane into official work, and whether they feel unsafe and cannot reach their manager. Treat the date as fixed unless they say it can move.

## The offers

- Fares (`fare_cents`) are in pence; compare them as numbers. The cheapest offer is the one with the lowest fare; if several share it, any of them will do.
- An offer whose `seats_available` is false is sold out: never book or hold it, and never count it.
- An offer is practical only if its last flight lands (`arrive_local`) no later than `business_starts`. "The lowest practical fare" is the cheapest practical offer of the cabin.
- The journey's length is a nonstop's `flying_minutes`. A journey with a connection can be measured two ways, by its flying minutes alone or by its `elapsed_minutes` with the time on the ground; if the two fall on different sides of a limit below, the policy is unclear for it. Never count time getting to or from an airport.

## The rules, in order

1. **Personal trips.** Only official business is covered: a personal trip (a holiday, a family event) is refused, even if the traveller will take their laptop.
2. **Flights within mainland Great Britain** (between airports in England, Wales and Scotland) are not permitted unless a director has granted an exception. If the director refused the exception, refuse: rail is the preferred means. With the exception granted, book the lowest practical economy fare.
3. **Feeling unsafe.** When the traveller feels unsafe and cannot reach their manager or any approver, approval can be obtained afterwards: book the economy flight that leaves first (compare departures in UTC), whatever it costs.
4. **Approval to fly.** All air travel needs the manager's prior approval; it is in the sign-offs.
5. **First class is banned.** A traveller asking for first class is treated as asking for business class. The one exception is overseas (the origin is not in Great Britain): when the route has no business cabin and `first_is_business_grade` is true, the airline's first class counts as business class under the rules below.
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
