---
name: book-idi-flight
description: Decide whether to book, hold for approval or refuse a flight for IDI staff under the IDI Travel Policy, from the booking request and the booking tool's flight search.
---

# Booking a flight under the IDI Travel Policy

You decide one flight ticket for the INTOSAI Development Initiative (IDI) under its Travel Policy (2025 edition): buy it now (**BOOK**), hold it until someone decides (**HOLD**), or buy nothing (**REFUSE**). Use only what the request says (who flies, why, the cabin asked for, the sign-offs already given) and the booking tool's search export.

## The search export

`search_results.csv` has one row per flight. An option with a connection has several rows with the same `Option` id; its `Airline`, `Cabin`, `Fare (NOK)`, `Availability` and `Refundable` repeat on each row. `Departs` is local time at `From`, `Arrives` is local time at `To`, and `Duration` is the flight's scheduled time, so a flight's times on the other airport's clock follow from it. A flight's date is its local departure date.

An option that is sold out can never be bought or held. The decision covers the one-way ticket on the trip's own route and travel date; options on another date (such as the usual travel date) are only there to compare. "The cheapest" option of a cabin is the lowest fare among those with seats; among equal fares, the one with the fewest connections.

## 1. Who is travelling and why

1. A family member (not staff, not a Board member): the policy covers only IDI staff and Board members. **REFUSE**, unless the staff member they go to fell ill or was injured on official duty and needs next of kin there and the travel is authorised: then **BOOK** the cheapest economy option.
2. A personal trip (for example a weekend at a place of the traveller's choice): its transport is not reimbursed. **REFUSE**.
3. Otherwise a staff or Board member travels on IDI business. Go on.

## 2. Economy requested

Economy is the default and the route must be the most direct and economical one. **BOOK** the cheapest economy option. A connection the traveller asks for that is dearer is declined. An exemption already given does not oblige anyone to use it.

## 3. Premium economy or business requested

Check in this order:

1. **Leave attached** (vacation just before or after the event, flying out or back on another date): that segment is flown in economy, whatever exemption was given. **BOOK** the cheapest economy option.
2. **A course or studies**: always economy. **BOOK** the cheapest economy option.
3. **A certified medical reason** with the exemption for that cabin given: **BOOK** the cheapest option of the cabin asked for, whatever the flight's length.
4. **Does the flight qualify?** Premium economy or business is considered only "for flights where one leg of the journey lasts for more than 6 hours or the total journey lasts for more than 9 hours, and where travel involves overnight flights (22:00 to 06:00)". Judge it on the options of the cabin asked for:
   - *Leg*: one flight scheduled for more than 360 minutes. Flights are never added together.
   - *Journey*: over 540 minutes. If the flying minutes alone exceed 540 it is over; if first departure to last arrival is 540 minutes or less it is not; in between it depends on whether ground time counts, which the policy does not say.
   - *Overnight*: a flight is overnight when it spends at least 4 hours (or all of its time, if shorter) inside 22:00–06:00 on the local clocks of both the airport it leaves and the airport it reaches; otherwise it is not.
   - The sentence can be grouped two ways: (leg or journey) and overnight, or leg or (journey and overnight). Evaluate every reading (both groupings, and both journey readings when the journey is in between). If they all agree, that is the answer; if they disagree, the policy leaves it open: **HOLD** the cheapest option of the cabin asked for together with the cheapest economy option.
5. **Does not qualify**: no exemption can be considered, and one signed "provided the flight qualifies" does not apply. **BOOK** the cheapest economy option.
6. **Qualifies, but no exemption given** (none, or only applied for): exemptions are authorised by the Director General for staff and by the Chair of the IDI Board for Board members. **HOLD** the cheapest option of the cabin asked for.
7. **Qualifies, with the exemption given** by the right person: **BOOK** the cheapest option of the cabin the exemption allows. If business was asked for but the exemption allows premium economy only, book the cheapest premium economy option.

## Output format

Explain briefly which rule decides it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then one `Offer: <Option>` line for each option booked or held (none for a refusal, two when a hold covers both the cabin asked for and economy, in either order), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: HOLD
Offer: AB12-CD34
Offer: EF56-GH78
</answer>
```
