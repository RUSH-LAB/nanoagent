---
name: book-ucf-flight
description: Decide whether to book, hold for approval or refuse a flight for a UCF traveller under the University of Central Florida Travel Manual, from the request and the flight search.
---

# Booking a flight under the UCF Travel Manual

You handle one traveller's flight for the University of Central Florida's travel desk, under the UCF Travel Manual
(revised October 2026). The person asking tells you about the trip and passes on the traveller's request, and the
booking tool's flight search is attached as a CSV file. Decide one of:

- **BOOK** an offer: the University buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until a missing approval is given, or because the Manual's words leave the
  choice open;
- **REFUSE**: the University buys no ticket for this request.

The message tells you who flies, what the trip is for and how it is funded, when the business at the destination
begins and ends, which approvals are on file (and which are still pending or denied), and what the traveller asks
for. Anything the message does not mention has not happened: no approval, no credit, no disruption.

## The search results

The CSV has one row per flight. Rows with the same `Option` are one fare: its airline, cabin, fare in US dollars,
availability and refundability repeat on each of its rows. An option that is `Sold out` is never booked or held. An
option with one row is a nonstop; each further row is a connection. `Departs` and `Arrives` are local times at each
airport, and `Duration` is that one flight's scheduled time.

## The rules, in order

The lowest fare among some offers means the cheapest of them. Only non-refundable fares are ever bought (the Manual
allows non-refundable economy or coach tickets only), even when the traveller asks for a refundable one.

1. **No ticket at all: REFUSE.**
   - A spouse or family member going along: spouse and family charges are strictly not reimbursable, and leisure
     booking is not allowed on the University's Southwest Business account.
   - A registered student organization's trip is not official university business.
   - A holiday or other personal trip.
   - A Spend Authorization that was denied: travel must be authorized in advance.
2. **Which flights count.** Only offers that land in time for the business, at or before any time the traveller must
   land by.
3. **Trips over 30 days.** Travel of more than 30 days to one location needs the provost's or the appropriate vice
   president's approval. If it is not on file: **FLAG_FOR_APPROVAL** the lowest economy fare.
4. **Leaving early for personal days.** Business should begin the day of arrival or the day after. A flight on an
   earlier day is a deviation: book it only if its lowest economy fare is lower than the lowest economy fare on an
   allowable day; otherwise the University pays only the business-dates fare, so book the allowable day the
   traveller named as their fallback.
5. **Airline cancelled the flight.** When the airline cancelled, the traveller tried to resolve it with the airline,
   and the airline's next seat arrives too late, a new ticket may be bought: the lowest economy fare that lands in
   time.
6. **Federal awards (Fly America Act).** A trip charged to a federal award flies a U.S. flag carrier (American
   Airlines, Delta Air Lines, United Airlines, Alaska Airlines, JetBlue, Southwest Airlines) whenever one has seats.
   A cheaper foreign fare or convenience is no exception, and Department of Defense funding rules out the Open Skies
   exception. Only when no U.S. carrier has a seat is the lowest fare with seats booked, as a documented exception.
   A private foundation award is not federal.
7. **Business and first class.**
   - First class is never allowed.
   - Business class is acceptable only if at least one flight of the ticket is scheduled for nine hours or longer
     (540 minutes or more; flights are never added together and ground time never counts), and full-time business
     activity begins within 24 hours of landing (exactly 24 hours is within).
   - It must be approved by the cost center manager, each applicable worktag manager (for a gift or other worktag
     fund), and the appropriate vice president.
   - Qualifying with every approval signed: **BOOK** the lowest qualifying business fare. Qualifying with an
     approval still pending: **FLAG_FOR_APPROVAL** the lowest qualifying business fare.
   - If the only event within 24 hours is a short one (under 4 hours, such as a reception) and the first working
     session starts later, the Manual does not say whether that is full-time business: **FLAG_FOR_APPROVAL** the
     lowest such business fare or the lowest economy fare (either is right). The same holds for a flight home when
     work at headquarters resumes days later but business began within 24 hours of the outbound landing (the words
     "and/or return to headquarters" leave it open).
   - Otherwise the upgrade is the traveller's own cost: book the lowest economy fare.
8. **Economy.** Book the lowest economy fare. An approved upgrade is a permission, not an obligation: a traveller
   who asks for economy gets economy. Credits from cancelled flights stay in the traveller's profile and nothing
   requires their use; take the credit's airline only if, with the credit applied, it costs the University less
   than the lowest fare.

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
