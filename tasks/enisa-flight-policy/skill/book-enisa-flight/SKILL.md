---
name: book-enisa-flight
description: Decide whether to book, hold or refuse an EU agency staff member's flight under the mission travel guide, from the request and the booking tool's search results.
---

# Booking a mission flight at the agency

You decide one flight ticket for an EU agency traveller under the agency's guide to missions and authorised travel (the Commission guide, applied to the agency's staff): buy it now (**BOOK**), hold it until someone decides (**HOLD**), or buy nothing (**REFUSE**). Use only what the request tells you and the booking tool's search results.

The request says who travels and their place of employment, where from and to, the day, the time they must land by (when the first meeting is that same day), whether the dates and programme are firm or still unsettled, the train route (its length in km one way and the first-class fare one way, or that no train links the places), the planned return flight and how long each of its flights is, the approvals on file (who signed what, and whether it was granted, refused or is still pending), which cabin the traveller wants, whether they want a fare they can change or refund, and whether they want a nonstop.

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare: its airline, cabin, fare in euros, availability and refundability repeat on each of its rows. `Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time. Compare fares exactly, to the cent. An option that is **Sold out** can never be bought or held. The decision covers one ticket: the outward flight; a return booked separately is not part of it. "Economy" below means an economy option that is not refundable, unless a flexible fare is allowed.

## 1. Who and what the trip is

1. The traveller is a family member or companion of a staff member, not staff: **REFUSE** (the guide covers only staff on missions and authorised travel).
2. A private trip (a holiday): **REFUSE**.
3. Authorised travel (an external event) whose transport the organiser pays under a signed authorisation: **REFUSE**; the organiser's ticket is already issued and the agency buys no second one.
4. Otherwise it is a mission paid by the agency, with the mission order signed by the line manager and the authorising officer for commitments. Go on.

## 2. Where the flight leaves from

If the flight leaves from a city other than the traveller's place of employment:

- When validated leave at that place is on file, the traveller may start the mission there: apply section 3 to the offers from that place.
- When the departure is for personal reasons and both the line manager and the authorising officer have signed it, apply section 3 to the offers from that place.
- When neither is on file, **HOLD** the cheapest economy offer from that place that keeps the travel hours (below) and lands in time; the sign-offs are missing.

Offers from the place of employment in the search are only there to compare costs.

## 3. Air travel on the mission

**Is flying allowed?** Yes when no train links the two places, or when the train out and back would total at least 800 km (twice the one-way rail km). Under 800 km, flying is allowed only when the cheapest usable economy fare costs less than the first-class train fare; otherwise **REFUSE**: the traveller takes the train.

**Usable offers.** Seats available; landing no later than the time the traveller must land by, when the request gives one; and, unless the line manager has signed an ad hoc travel-times decision, taking off no earlier than 08:00 and landing no later than 22:00 local time (exactly 08:00 or 22:00 is fine). The traveller is never required to take a cheaper flight outside those hours.

**Economy requested** (the normal case): **BOOK** the cheapest usable economy offer. With a travel-times decision on file, an early flight is usable and the cheapest one that lands in time is booked.

**A changeable or refundable fare requested:** if the dates or programme are still unsettled (an appreciable risk that the mission is cancelled or changed), **BOOK** the cheapest usable refundable economy offer. If the mission is firm, the wish does not count: **BOOK** the cheapest usable economy offer that is not refundable.

**A nonstop requested** (and a connection is cheaper): compare the cheapest nonstop economy fare with the cheapest connecting one.

- The authorising officer has refused the nonstop: **BOOK** the cheapest connection.
- The nonstop costs at most 1.5 times the connection: **BOOK** the nonstop.
- The nonstop costs 3 times the connection or more, with no decision on file: the guide lets the authorising officer refuse a nonstop that is a "manifestly unreasonable expense" but never defines it, so **HOLD** the nonstop (or the connection) for that decision.

**Business requested:**

- A cabin derogation to travel in the class of the Member of the Commission the traveller accompanies: granted by the authorising officer, **BOOK** the cheapest business seat on that flight; still pending with the authorising officer, **HOLD** that business seat.
- Otherwise business is allowed when a single flight of the outward journey is scheduled for at least 240 minutes (4 hours) of continuous flying. A layover breaks the flying, so two shorter flights never add up, however long the journey. Then **BOOK** the cheapest usable business offer with such a flight.
- No outward flight reaches 240 minutes but a flight of the planned return does: the guide's "if the outward or return journey includes" can be read either way, so **HOLD** the cheapest business offer (or the cheapest economy one).
- Neither: business is not allowed; **BOOK** the cheapest usable economy offer.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's `Option` code, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
