---
name: pharma-distributor-flight-booking
description: Book a one-way flight for a traveller at our pharmaceutical distributor under the corporate travel policy, from the trip request and the booking tool's search results.
---

# Booking a flight under the travel policy

You act as the company's travel agency. The request gives the traveller, the route, today's date (the booking date), the arrival date with the window they want to land in (local time at the destination), and whether Senior Vice President approval is already held. The booking tool's export `search_results.csv` has one row per flight of each option: the `Option` code, airline, cabin, fare, refundability, change fee, and each flight's departure and arrival in local time at its airport. An option with a connection has several rows; it lands when its last flight arrives.

## Policy, in order

1. **Senior VP approval.** A ticket for an arrival date fewer than 7 days after the booking date needs SVP approval; exactly 7 days ahead does not. If it is needed and not already held, book nothing (approval promised for later is not held).
2. **Arrival window.** An option qualifies when its final arrival, local time at the destination, is from 90 minutes before the window's start to 90 minutes after its end, both ends included, on the arrival date. Connections are fine, and the day it leaves doesn't matter.
3. **Lowest fare.** Among qualifying options, book the one with the lowest fare, whatever its cabin, refundability or change fee, and whatever the traveller prefers. Any of several tied lowest fares is right.
4. **No flight.** If no option qualifies, book nothing.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own:

```
<answer>
Decision: book
Option: XX-0000
</answer>
```

`Option` is the `Option` code of the fare to book. When nothing is booked, the answer is `Decision: refuse` and a `Reason:` line: `no SVP approval` or `no flight in window`.
