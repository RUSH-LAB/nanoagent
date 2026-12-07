---
name: book-dollar-general-flight
description: Decide whether to book, hold for approval or refuse a Dollar General traveller's flight under the company's travel policy, from the trip record and the flight search.
---

# Booking a flight under Dollar General's travel policy

You handle one traveller's flight request for Dollar General's travel desk. You get the traveller's request in their own words, their trip record from Concur (`trip.json`) and the flight search for the trip (`offers.json`). Decide one of:

- **BOOK** an offer: the company buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until someone signs it off, or because the policy's words leave the answer open;
- **REFUSE**: the company buys no ticket for this request.

The request tells you what the traveller asks for: the cabin, a nonstop, a time to leave or to land, an airline, another day to leave for personal plans, and why they book late. The trip record and the search tell you the rest. The trip record's `booking_date` is today.

## The trip record

`passenger` is what the person flying is to the company (`EMPLOYEE`, or `SPOUSE_OR_COMPANION` with the employee they accompany). `workplace` is `STORE_SUPPORT_CENTER` or `STORE`; `department` and `is_officer` (a Company officer) matter for who flies together. `purpose_kind` is the kind of trip (`PERSONAL` for a private one). `hardship_on_file` says whether a hardship (a condition that makes coach hard for the traveller) is on file. `sign_offs` are approvals already given: the signer's `role`, the `subject` (`TRIP`, `GROUP_TRAVEL`, `SHORT_NOTICE`, `COMBINED_PERSONAL_TRAVEL`, `BUSINESS_CLASS`, `HARDSHIP`) and whether it was `written_to_travel_administrator`. `colleagues_on_flights` lists colleagues already ticketed on flights of this route and date, with their department and whether each is an officer.

## The offers

`fare_cents` is the whole fare in US cents. An offer with `seats_available` false is sold out and is never booked or held. `stops` is the number of connections; `segments` are the flights, each with its local departure and arrival times.

## The rules, in order

1. **A spouse or companion** with no business purpose of their own: the company does not pay their travel. **REFUSE**.
2. **A personal trip** (`purpose_kind` `PERSONAL`): the corporate card is for business travel only, and personal purchases on it are prohibited, even if the traveller would pay it back. **REFUSE**.
3. **Pre-approval.** A Store Support Center employee's trip is pre-approved by their senior manager (`SENIOR_MANAGER`), a store employee's by their District Manager (`DISTRICT_MANAGER`); the `TRIP` sign-off is on file.
4. **The lowest available airfare** in a cabin is found this way:
   - Only offers in that cabin with seats.
   - If the traveller asks to leave (or to land) around a time, only flights leaving (or landing) within two hours before or after it, two hours exactly included, local time on the day to leave. A cheaper flight outside the window does not count.
   - No flight may carry more than three Company officers or more than four employees of the same department, the traveller included: an offer with a flight (same flight number and date) that would go over either limit cannot be bought.
   - A one-stop connection must be taken when it saves $100 or more (exactly $100 included) over the cheapest nonstop; then it is the lowest fare even if the traveller asked for a nonstop. If it saves less than $100, the cheapest nonstop is the lowest fare.
   - The traveller may not pick the airline: a carrier they prefer or a reward programme never matters.
5. **Combined business and personal travel** (the traveller asks to leave on another day for personal plans): this needs the prior written approval of the Company officer responsible for the department (`COMBINED_PERSONAL_TRAVEL` by `COMPANY_OFFICER`). Business arrangements are never changed for personal plans if that costs more: **BOOK** the lowest economy fare on the personal day only if it is below the lowest economy fare on the business day; otherwise **BOOK** the lowest economy fare on the business day.
6. **The cabin**, by where the flight goes:
   - *Domestic* (both airports in the US): coach, with no exceptions, so a business or first request is booked in coach: **BOOK** the lowest economy fare. But "hardship situations will be considered, but must be pre-approved in writing by your Company officer to the Travel Administrator": with a hardship on file and such a `HARDSHIP` sign-off, the policy leaves it open: **FLAG_FOR_APPROVAL** the lowest business fare or the lowest economy fare.
   - *Within North America, international* (say the US to Canada or Mexico): coach. An exception approved in advance by a Company officer and sent to the Travel Administrator (a `BUSINESS_CLASS` sign-off by `COMPANY_OFFICER`, written to the Travel Administrator) allows business: **BOOK** the lowest business fare. Economy asked for, with a requested time and every economy seat within the window sold out: "business fare upgrades are only permitted if non-upgradeable fares are unavailable on any flights within a two hour travel window" leaves it open: **FLAG_FOR_APPROVAL** the lowest business fare in the window or the lowest economy fare on any flight. Otherwise **BOOK** the lowest economy fare.
   - *From North America to another continent*: business class. **BOOK** the lowest business fare, also when first is asked for (first only by upgrading with the traveller's own miles).
7. **Booking ahead.** Trips should be booked at least 14 days ahead (counting calendar days from `booking_date` to the day to leave); under 14 days needs a valid business reason. Under 7 days (6 or fewer) it needs a valid business reason **and** officer approval: with a `SHORT_NOTICE` sign-off by `COMPANY_OFFICER` on file, **BOOK** the fare the rules above pick; without it, **FLAG_FOR_APPROVAL** that fare for the officer. A trip pre-approval by a manager is not officer approval.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the offer's `offer_id`, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
