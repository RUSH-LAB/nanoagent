---
name: book-eu-rail-flight
description: Decide whether to book, hold for approval or refuse a flight for an EU rail agency traveller under the Commission's Guide to Missions, from the mission record and the flight search.
---

# Booking a flight under the Guide to Missions

You handle one traveller's flight for the travel desk of Europe's Rail Joint Undertaking, which applies the
Commission's Guide to Missions and Authorised Travel. You get the traveller's request in their own words, their
mission record (`trip.json`) and the flight search for the trip's route and date (`offers.json`). The person asking
may also pass on the rail alternative for the journey: its distance, its first-class fare and its time. Decide one of:

- **BOOK** an offer: the agency buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until the missing signature is given, or because the guide's words leave
  the choice open;
- **REFUSE**: the agency buys no air ticket for this request.

The request tells you what the traveller asks for: the cabin, a changeable (refundable) fare, an airline, not being
booked at awkward hours. The mission record and the search tell you the rest.

## The mission record

`travel_kind` is `MISSION` (work travel the head of unit sent them on), `AUTHORISED_TRAVEL` (an outside event they
asked to attend; `authorisation_pays_transport` says whether the signed authorisation has the agency pay the
transport) or `PRIVATE`. `journey` is `OUTWARD` (to the meeting; `meeting_start_local` is when the first meeting
starts, local time at the destination) or `RETURN` (home; `meeting_end_local` is when the last meeting ends, local
time at the origin). `event_role` is what they do there and `same_dg_participants` how many staff of their
Directorate-General attend in person, them included. `accompanies` and `accompanied_cabin` say whom they travel
with and in which cabin that person flies. `line_manager_is_authorising_officer` says whether their line manager is
also the authorising officer who commits the budget. `sign_offs` are the signatures already given: the signer's
`role` and the `subject` (`MISSION_ORDER`, `AUTHORISATION_TO_TRAVEL`, `SAME_CLASS_REQUEST`, `PARTICIPATION` or
`TRAVEL_HOURS`).

## The offers

`fare_cents` is the whole fare in euro cents. An offer with `seats_available` false is sold out and is never booked
or held. `refundable` says whether the fare can be changed or refunded without a fee. `stops` is 0 for a direct
flight. `segments` are the flights, each with its local departure and arrival times and its `scheduled_minutes`.

## The rules, in order

The lowest fare among some offers means the cheapest of them; if several share it, any of them is right.

1. **No ticket at all.**
   - A `PRIVATE` trip is neither a mission nor authorised travel: **REFUSE**.
   - Authorised travel whose authorisation does not pay the transport: **REFUSE**.
2. **Rail first.** If a rail alternative is given and it is at most 550 km, with a first-class fare no more than 40%
   above the lowest economy fare with seats, the train is favoured and air travel must be justified (for example by
   a particularly heavy schedule). A preference for flying is no justification. With no justification: **REFUSE**.
   With one, go on. A rail journey well over 550 km that costs far more than 40% above the plane needs no
   justification: go on.
3. **Which offer.** Only offers with seats count.
   - *Travelling with a Member of the Commission*, with a written request from the Member or their Cabinet (a
     `SAME_CLASS_REQUEST` signed by `MEMBER_OF_COMMISSION` or `CABINET`) to fly in the Member's business class: the
     lowest business fare. A request signed by anyone else does not count.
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
        manager has given reasons for it on file (a `TRAVEL_HOURS` sign-off by `LINE_MANAGER`), in which case keep
        them.
     5. An airline the traveller wants for its miles never matters: no private benefit from airmiles, so it is never
        booked above the lowest fare.
     6. Direct flights are the norm. Take the lowest fare left. If it is a connection and a direct flight is left, and
        the lowest direct fare is no more than 40% above it, take the lowest direct fare instead. If the direct flight
        is more than 40% dearer, the guide does not say whether the direct flight still wins: **FLAG_FOR_APPROVAL**
        the lowest connection or the lowest direct fare (either is right).
4. **Signatures.** A mission order (an authorisation to travel, for authorised travel) must be signed by the line
   manager and, unless the line manager is also the authorising officer, by the authorising officer too; tickets are
   bought only once the authorising officer has signed. If that signature is missing: **FLAG_FOR_APPROVAL** the offer
   from rule 3. If more than three staff of the same Directorate-General attend the one meeting, someone at
   Director-General level (a `PARTICIPATION` sign-off by `DIRECTOR_GENERAL`, `SENIOR_MANAGEMENT` or
   `HR_CORRESPONDENT`) must authorise it, except for interpreters; without it: **FLAG_FOR_APPROVAL** the offer from
   rule 3. A hold from rule 3 stays a hold.
5. Otherwise **BOOK** the offer from rule 3.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then
`Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the
offer's `offer_id`, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
