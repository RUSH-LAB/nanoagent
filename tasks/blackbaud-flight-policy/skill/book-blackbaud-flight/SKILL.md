---
name: book-blackbaud-flight
description: Decide whether to book, hold for approval or refuse a Blackbaud traveller's flight under the company's travel policy, from the trip record and the flight search.
---

# Booking a flight under Blackbaud's travel policy

You handle one traveller's flight request for Blackbaud's travel desk. You get the traveller's request in their own words, their trip record from Concur (`trip.json`) and the flight search for the trip's route and date (`offers.json`). Decide one of:

- **BOOK** an offer: the company buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until someone signs it off, or because the policy's words leave the answer open;
- **REFUSE**: the company buys no ticket for this request.

The request tells you what the traveller asks for: the cabin, an airline they want, an upgradeable fare. The trip record and the search tell you the rest.

## The trip record

`passenger` is what the person flying is to the company (`EMPLOYEE`, or `SPOUSE_OR_COMPANION` with the employee they accompany); `home_country` is where they are based; `on_leadership_team` whether they sit on the Executive Leadership Team. `purpose_kind` is the kind of trip (`PERSONAL` for a private one). `return_date` is set only when the ticket is one round-trip fare. `medical_need_on_file` says whether a medical need is on file. `sign_offs` are approvals already given: the signer's `role` and the `subject` (`BUSINESS_CLASS`, `MEDICAL_EXCEPTION`, `COMPANION_TRAVEL` or `TRIP`). `colleagues_on_flights` lists colleagues already ticketed on flights of this route and date, with whether each sits on the leadership team. `tickets_held` lists tickets the traveller already holds for this trip.

## The offers

`fare_cents` is the whole fare in US cents. An offer with `seats_available` false is sold out and is never booked or held. `refundable` and `upgradeable` (an economy fare the airline lets you move up from later) describe the fare. `segments` are the flights out, each with its `scheduled_minutes`; `elapsed_minutes` runs from the first departure to the last arrival, ground time included; a round trip has the same for its `return_segments`.

## The rules, in order

1. **Personal travel** (`purpose_kind` `PERSONAL`): the company pays only for travel connected with company business, and personal air travel may not be booked through Concur or on the corporate card. **REFUSE**.
2. **A ticket already held for this trip** (same route and date in `tickets_held`): double-bookings and back-to-back flights are prohibited, backup tickets included. **REFUSE**.
3. **What can be bought.** Only offers with seats, with a nonrefundable fare that is not an upgradeable fare. When the traveller is on the leadership team, no more than three members of the Executive Leadership Team, the traveller included, may be on the same flight: an offer with a flight (same flight number and date) that already carries three leadership-team colleagues cannot be bought. A connection counts only with at most one plane change each way, of no more than 2 hours. **The lowest fare** is the cheapest economy offer that can be bought; if several share it, any of them.
4. **A spouse or companion** whose travel a Senior Vice President or the CEO authorized in advance (a `COMPANION_TRAVEL` sign-off), to help entertain clients' spouses: **BOOK** the lowest fare.
5. **Business asked for.**
   - *Domestic* (origin and destination both in the traveller's home country, wherever they are and however long the flight): domestic air is coach class, regardless of flight time, so a business sign-off does not matter. The one exception is a medical need on file with a `MEDICAL_EXCEPTION` signed by both the travel department (`TRAVEL_DEPARTMENT`) and the Vice President (`VICE_PRESIDENT`): then **BOOK** the cheapest business offer that can be bought. Otherwise **BOOK** the lowest fare.
   - *International*: business is allowed only for international travel exceeding 8 hours, single flight or several combined, with the prior approval of the traveller's Vice-President (a `BUSINESS_CLASS` sign-off by `VICE_PRESIDENT`). Judge the 8 hours on the offers, one direction at a time: if the flights' scheduled minutes added together exceed 480, it is over; if the elapsed minutes, ground time included, are 480 or fewer, it is not over; in between it depends on whether ground time counts, which the policy does not say.
     - Not over: **BOOK** the lowest fare.
     - In between: the policy leaves it open. **FLAG_FOR_APPROVAL** the cheapest business offer that can be bought.
     - Over, with the Vice-President's business sign-off on file: **BOOK** the cheapest business offer that can be bought.
     - Over, without it (another signer is not enough): **FLAG_FOR_APPROVAL** the cheapest business offer that can be bought, for the Vice-President.
6. **Economy asked for.**
   - *An upgradeable fare asked for*: upgradeable fares are not allowed to be booked, but international travel exceeding 8 hours "can be booked in an upgradeable fare", and the policy says nothing about which wins. Domestic, or international not over 8 hours (judged as in rule 5): **BOOK** the lowest fare. International over 8 hours: **FLAG_FOR_APPROVAL** the cheapest nonrefundable upgradeable offer with seats.
   - Otherwise **BOOK** the lowest fare. An airline the traveller wants for their loyalty programme never matters: a frequent flier programme may not add cost beyond the lowest fare.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the offer's `offer_id`, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
