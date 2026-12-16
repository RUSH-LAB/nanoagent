---
name: book-dollar-general-flight
description: Decide whether to book, hold for approval or refuse a Dollar General traveller's flight under the company's travel policy, from the request and the booking tool's search results.
---

# Booking a flight under Dollar General's travel policy

You handle one traveller's flight request for Dollar General's travel desk. Use only what the request tells you and the booking tool's search results. The request tells you who flies (an employee, or a spouse or companion going with one), whether they work at the Store Support Center or in a store, their department and whether they are a Company officer; where, when and why they fly; what they ask for (the cabin, a nonstop, a time to leave or to land, an airline, another day to leave for personal plans) and why they book late; any hardship on file (a condition that makes coach hard for the traveller); approvals already given (who signed, for what: the trip, group travel, short notice, combined personal travel, business class, a hardship; and whether it was put in writing to the Travel Administrator); and colleagues already ticketed on flights of the same route and date, with their department and whether each is an officer. Count days from today, the day the request reaches you. Decide one of:

- **BOOK** an offer: the company buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until someone signs it off, or because the policy's words leave the answer open;
- **REFUSE**: the company buys no ticket for this request.

## Reading the search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare: its airline, cabin, fare in US dollars, availability and refundability repeat on each of its rows. `Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time. An option with one row is a nonstop; with two, a one-stop connection. An option that is **Sold out** is never booked or held.

## The rules, in order

1. **A spouse or companion** with no business purpose of their own: the company does not pay their travel. **REFUSE**.
2. **A personal trip**: the corporate card is for business travel only, and personal purchases on it are prohibited, even if the traveller would pay it back. **REFUSE**.
3. **Pre-approval.** A Store Support Center employee's trip is pre-approved by their senior manager, a store employee's by their District Manager; that approval of the trip has been given.
4. **The lowest available airfare** in a cabin is found this way:
   - Only options in that cabin with seats.
   - If the traveller asks to leave (or to land) around a time, only flights leaving (or landing) within two hours before or after it, two hours exactly included, local time on the day to leave. A cheaper flight outside the window does not count.
   - No flight may carry more than three Company officers or more than four employees of the same department, the traveller included: an option with a flight (same flight number and date) that would go over either limit cannot be bought.
   - A one-stop connection must be taken when it saves $100 or more (exactly $100 included) over the cheapest nonstop; then it is the lowest fare even if the traveller asked for a nonstop. If it saves less than $100, the cheapest nonstop is the lowest fare.
   - The traveller may not pick the airline: a carrier they prefer or a reward programme never matters.
5. **Combined business and personal travel** (the traveller asks to leave on another day for personal plans): this needs the prior written approval of the Company officer responsible for the department. Business arrangements are never changed for personal plans if that costs more: **BOOK** the lowest economy fare on the personal day only if it is below the lowest economy fare on the business day; otherwise **BOOK** the lowest economy fare on the business day.
6. **The cabin**, by where the flight goes:
   - *Domestic* (both airports in the US): coach, with no exceptions, so a business or first request is booked in coach: **BOOK** the lowest economy fare. But "hardship situations will be considered, but must be pre-approved in writing by your Company officer to the Travel Administrator": with a hardship on file and a Company officer's hardship approval written to the Travel Administrator, the policy leaves it open: **FLAG_FOR_APPROVAL** the lowest business fare or the lowest economy fare.
   - *Within North America, international* (say the US to Canada or Mexico): coach. An exception approved in advance by a Company officer and sent to the Travel Administrator (a business class approval in writing to the Travel Administrator) allows business: **BOOK** the lowest business fare. Economy asked for, with a requested time and every economy seat within the window sold out: "business fare upgrades are only permitted if non-upgradeable fares are unavailable on any flights within a two hour travel window" leaves it open: **FLAG_FOR_APPROVAL** the lowest business fare in the window or the lowest economy fare on any flight. Otherwise **BOOK** the lowest economy fare.
   - *From North America to another continent*: business class. **BOOK** the lowest business fare, also when first is asked for (first only by upgrading with the traveller's own miles).
7. **Booking ahead.** Trips should be booked at least 14 days ahead (counting calendar days from today to the day to leave); under 14 days needs a valid business reason. Under 7 days (6 or fewer) it needs a valid business reason **and** officer approval: with a Company officer's short-notice approval given, **BOOK** the fare the rules above pick; without it, **FLAG_FOR_APPROVAL** that fare for the officer. A trip pre-approval by a manager is not officer approval.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's `Option` code, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
