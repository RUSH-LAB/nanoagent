---
name: book-vt-flight
description: Book one outbound flight for a Virginia Tech traveller under the university's air travel policy (Procedure 20335e), saying what is reimbursable and which documents the booking needs.
---

# Booking a flight under Virginia Tech's air travel policy

The travel desk passes on one traveller's request: who they are and where they are based, the destination and travel date, today's date, the cabin they ask for, how the trip is funded, any personal days added to the trip, how many bags they check, any extras they want, and, if there is one, when their first meeting starts in the destination's local time. The booking tool's search results are attached as a CSV. Book the one outbound flight the policy allows. The traveller's wishes never override the policy.

## The search results

The CSV has one row per flight. An option is one itinerary in one cabin. An itinerary with a connection has a row for each flight under the same `Option`, and the same flights in another cabin are a different option. `Fare (USD)` is the option's whole fare. `Duration` is that one flight's time in the air. The flight number's prefix is the airline that **sells** the flight (`UA 9123` is sold by United), and `Airline` notes when a partner operates it. Times are local.

## The rules

1. **Too early to buy.** A ticket may be bought at most 90 days before travel. If the travel date is more than 90 days after today, nothing is booked and the trip needs an exception. Exactly 90 days is fine.
2. **Departure airports.** Travellers based in Blacksburg or Roanoke fly only from Charlotte (CLT), Greensboro (GSO), Raleigh-Durham (RDU), Richmond (RIC), Roanoke (ROA), Washington National (DCA) or Washington Dulles (IAD). An option from any other airport, Atlanta or Baltimore for example, is never allowed, however cheap.
3. **Domestic or international.** A trip is domestic when the destination is in the continental US. Honolulu, for example, is international.
4. **The cabin an itinerary allows.**
   - Domestic: economy.
   - International: premium economy when one single flight of the itinerary is in the air **more than 480 minutes**. Exactly 480 is not more. Business when one single flight is in the air more than 600 minutes **and** a business meeting starts within 3 hours of the final landing: from 0 to 180 minutes after it, both ends included. Never add legs together and never count layovers. A meeting that starts before the landing, or no meeting, never allows business.
   - On each itinerary, book the **lower** of the cabin the traveller asked for and the cabin the itinerary allows. Economy is lowest, then premium economy, business and first. First class is never reimbursed, so a request for first gets the allowed cabin.
5. **Fly America.** When an international trip is paid from a federal award, every flight must be sold under a US airline's flight number. A code-share sold by a US airline and operated by a foreign partner counts. A flight a foreign airline both sells and operates does not, whatever its partnerships. If any itinerary complies, only complying itineraries count. If none does, choose among all of them and the booking needs a Fly America exception form.
6. **Choosing.** Among the allowed itineraries, find the highest cabin any of them allows, and keep only those that allow it. Book the one with the lowest fare in that cabin. On a tie, take the earlier landing, then the lower itinerary number. The highest allowed cabin wins over a cheaper ticket.
7. **What is reimbursed.** The booked fare. When personal days are added to the trip, the lower of the booked fare and the business-days-only fare quoted on the cost comparison.
8. **Documents.**
   - A cost comparison when personal days are added.
   - A bag justification when the traveller checks more than one bag.
   - A Fly America exception form under rule 5.
9. **Never reimbursed.** Travel insurance and paid seat selection, if requested (no airline here requires a paid seat), and first class, if requested.

## Output format

Explain briefly, then end the reply with `<answer>`, then the lines below, then `</answer>`, each on a line of its own. When the trip is booked:

```
<answer>
Decision: book
Option: I123-Y
Reimbursable: $1042.20
Documents: cost comparison, bag justification
Not reimbursable: travel insurance
</answer>
```

`Option` is the option booked, as the CSV names it. `Documents` lists, separated by commas, any of `Fly America exception form`, `cost comparison` and `bag justification`, or says `none`. `Not reimbursable` lists any of `travel insurance`, `paid seat selection` and `first class`, or says `none`. When the trip needs an exception under rule 1, the only line is `Decision: needs exception`.
