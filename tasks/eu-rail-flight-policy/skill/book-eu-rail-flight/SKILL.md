---
name: book-eu-rail-flight
description: Decide whether to book, hold for approval or refuse a flight for an EU rail agency traveller under the Commission's Guide to Missions, from the mission record and the flight search.
---

# Booking a flight under the Guide to Missions

You handle one traveller's flight for the travel desk of Europe's Rail Joint Undertaking, which applies the
Commission's Guide to Missions and Authorised Travel. The person asking tells you about the trip and passes on the
traveller's request, and the booking tool's flight search for the route and date is in `search_results.csv`. They
may also pass on the rail alternative for the journey: its distance, its first-class fare and its time. Decide one of:

- **BOOK** an offer: the agency buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until the missing signature is given, or because the guide's words leave
  the choice open;
- **REFUSE**: the agency buys no air ticket for this request.

The message tells you what kind of trip it is (a mission, authorised travel to an outside event, or a private
trip), whether it is the journey out to a meeting (and when the first meeting starts) or the journey home (and when
the last meeting ends), which signatures are already given, and what the traveller asks for: the cabin, a changeable
(refundable) fare, an airline, not being booked at awkward hours. Anything the message does not mention has not
happened: no signature, no justification, no request.

## The search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one fare:
its airline, cabin, fare in euros, availability and refundability repeat on each of its rows. An option that is
`Sold out` is never booked or held. A refundable fare can be changed or refunded without a fee. An option with one
row is a direct flight. `Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's
scheduled time.

## The rules, in order

The lowest fare among some offers means the cheapest of them; if several share it, any of them is right.

1. **No ticket at all.**
   - A private trip is neither a mission nor authorised travel: **REFUSE**.
   - Authorised travel whose authorisation does not pay the transport: **REFUSE**.
2. **Rail first.** If a rail alternative is given and it is at most 550 km, with a first-class fare no more than 40%
   above the lowest economy fare with seats, the train is favoured and air travel must be justified (for example by
   a particularly heavy schedule). A preference for flying is no justification. With no justification: **REFUSE**.
   With one, go on. A rail journey well over 550 km that costs far more than 40% above the plane needs no
   justification: go on.
3. **Which offer.** Only offers with seats count.
   - *Travelling with a Member of the Commission*, with a written request from the Member or their Cabinet to fly
     in the Member's business class: the lowest business fare. A request signed by anyone else does not count.
   - *Business or premium economy asked for*: allowed only if the journey includes at least one segment of at least
     five hours of continuous flying, that is one flight scheduled at 300 minutes or more. Flights are never added
     together for this, and a flight of 299 minutes does not qualify. If no segment qualifies, the traveller flies
     economy under the economy rules below. If one does: for premium economy, the lowest premium economy fare; for
     business, the lowest business fare, unless premium economy is also sold on a qualifying flight, in which case
     the guide says premium economy "should" be the choice and does not say whether that rules out business, so
     **FLAG_FOR_APPROVAL** the lowest premium economy fare or the lowest business fare (either is right).
   - *Economy* (asked for, or the fallback), taking these steps in turn on the economy offers:
     1. A changeable fare asked for: only if the trip is known to be at risk of being called off or moved; then keep
        only refundable fares. Otherwise keep only non-refundable fares.
     2. Outward: leave out every flight landing at or after the time the first meeting starts.
     3. Return: the flight home must take off no more than three and a half hours (210 minutes) after the last
        meeting ends; leave out every later take-off.
     4. If the traveller asks not to be booked at hours they cannot be made to travel at, leave out flights taking off
        before 08:00 or landing after 22:00 (local times; 08:00 and 22:00 themselves are fine), unless their line
        manager has signed off reasons for those hours, in which case keep
        them.
     5. An airline the traveller wants for its miles never matters: no private benefit from airmiles, so it is never
        booked above the lowest fare.
     6. Direct flights are the norm. Take the lowest fare left. If it is a connection and a direct flight is left, and
        the lowest direct fare is no more than 40% above it, take the lowest direct fare instead. If the direct flight
        is more than 40% dearer, the guide does not say whether the direct flight still wins: **FLAG_FOR_APPROVAL**
        the lowest connection or the lowest direct fare (either is right).
4. **Signatures.** A mission order (an authorisation to travel, for authorised travel) must be signed by the line
   manager (their head of unit) and, unless the line manager is also the authorising officer, by the authorising officer too; tickets are
   bought only once the authorising officer has signed. If that signature is missing: **FLAG_FOR_APPROVAL** the offer
   from rule 3. If more than three staff of the same Directorate-General attend the one meeting, someone at
   Director-General level (the Director-General, senior management or the HR correspondent)
   must authorise it, except for interpreters; without it: **FLAG_FOR_APPROVAL** the offer from
   rule 3. A hold from rule 3 stays a hold.
5. Otherwise **BOOK** the offer from rule 3.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then
`Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the
option's `Option` code, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
