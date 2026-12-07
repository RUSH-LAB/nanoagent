---
name: book-miami-flight
description: Decide whether to book, hold for approval or refuse a flight for a University of Miami traveller under the University's Travel Policy, from the request and the flight search.
---

# Booking a flight under the University of Miami Travel Policy

You handle one traveller's flight for the University of Miami's travel desk, under the University's Travel Policy.
The person asking tells you about the trip and passes on the traveller's request, and the booking tool's flight
search is in `search_results.csv`. Decide one of:

- **BOOK** an offer: the University buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until the missing approval is given, or because the policy's words leave
  the choice open;
- **REFUSE**: the University buys no ticket for this request.

The message tells you who flies (faculty, staff or a student, or someone going along with a traveller), what the trip
is for and who pays for it, when the work at the destination begins, which approvals are on file, and what the
traveller asks for: the cabin, a nonstop, an airline, a time to leave, and their reason for a better cabin. Anything
the message does not mention has not happened: no approval, no reason.

## The search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one fare:
its airline, cabin, fare in US dollars, availability and refundability repeat on each of its rows. An option that is
`Sold out` is never booked or held. An option with one row is a nonstop; each further row is a connection.
`Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time. An option's
travel time runs from its first departure to its last arrival, ground time included.

## The rules, in order

The lowest fare among some offers means the cheapest of them; if several share it, any of them is right.

1. **No ticket at all.**
   - A personal trip is not University business: **REFUSE**.
   - A spouse, family member or anyone else going along with a traveller is not paid for, unless they hold a
     position with the University and travel to make a significant contribution: otherwise **REFUSE**.
2. **Approvals.** All University travel is approved in advance by the traveller's supervisor and by the supervising
   dean or vice president, and for faculty also by Faculty Affairs; the supervisor authorizes the trip before any
   arrangements are made. If nothing is approved yet: **FLAG_FOR_APPROVAL** the offer the rules below choose.
   International travel also needs its approvals on file; travel within the United States and its territories
   (Puerto Rico, Guam, American Samoa, the Virgin Islands) is domestic.
3. **Which flights count.** Only offers with seats on the travel day, landing at or before the time the work
   begins. If the traveller names a time to leave, only flights leaving within 2 hours of it (exactly 2 hours is
   inside). A trip charged to a federal award (an NSF or NIH grant, say) flies U.S. flag carriers only (American
   Airlines, Delta Air Lines, United Airlines, Alaska Airlines, JetBlue, Southwest Airlines), even when a foreign
   airline is cheaper.
4. **Which offer.**
   - *Economy*: the lowest logical fare, the lowest economy fare that counts. If the traveller asks for a nonstop and
     the lowest fare is a connection: when the connection saves more than $200 and adds no more than 2 hours of travel
     time, book the connection (a nonstop more than $200 over the lowest fare needs a business reason, and a
     preference is not one); when it saves less than $200, book the nonstop; when it saves more than $200 but adds
     more than 2 hours, either is right. An airline asked for to earn one's own miles is not a business reason: a fare
     on it more than $200 over the lowest fare is not booked.
   - *Premium economy*: needs an appropriate business reason for a flight under 4 hours. A flight scheduled at
     exactly 4 hours (240 minutes) is not under 4 hours. With no reason needed, book the lowest premium economy fare
     (within $200 of the lowest economy fare is within policy); otherwise the lowest economy fare. If every flight of
     a connection is under 4 hours but the whole journey is not, the policy does not say which counts:
     **FLAG_FOR_APPROVAL** the lowest premium economy fare or the lowest economy fare (either is right).
   - *Business*: needs an appropriate business reason for a flight under 8 hours (exactly 480 minutes is not under).
     Comfort is not a reason; economy sold out on every flight that lands in time is one, and then book the lowest
     business fare among the flights that land in time. If the traveller's reason is University work they will do on
     board, the policy does not define a business reason: **FLAG_FOR_APPROVAL** the lowest business fare or the
     lowest economy fare (either is right). With no reason needed, the lowest business fare within $200 of the lowest
     economy fare. Otherwise the lowest economy fare.
   - *A trip extended for personal days*: book the flight the traveller will take at its lowest economy fare;
     reimbursement is limited to the lesser of that and a comparison coach quote for the business dates.
5. Otherwise **BOOK** the offer from rule 4.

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
