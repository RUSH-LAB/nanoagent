---
name: book-oas-flight
description: Decide which flight to buy for a traveller of the OAS General Secretariat under its Travel Policy (AM 122, Appendix A), from the agency's search results, or whether to hold or refuse.
---

# Book a flight under the OAS General Secretariat's Travel Policy

The request comes from the traveller or a colleague: who flies and their position, where from and to, the date and when the work starts, why, the class asked for, any routing or airline preference, and the sign-offs on file with who signed them and when. The search export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Cabin`, `Fare (USD)`, `Availability` (`Sold out` cannot be bought), `Refundable`, `Direction`, `Flight`, `From`, `Departs`, `To`, `Arrives` (local times) and `Duration` (the flight's scheduled time). An option with several rows is a connection.

Decide one of **BOOK** an option (buy it now), **HOLD** an option (keep it until a sign-off arrives, or because the policy's words leave the answer open), or **REFUSE** (the GS/OAS buys no ticket).

## 1. What the GS/OAS pays for

- Every official trip is authorized in advance and in writing by the area's highest authority (the Director or Secretary, the Chief of Staff or the Secretary General). Only the Secretary General, the Assistant Secretary General and the Chair of the Permanent Council may approve their own trip.
- A vacation or other personal trip: **REFUSE**.
- **Travel paid by a third party.** When the traveller already has travel plans paid by someone else, the GS/OAS pays only the additional expenses of deviating from them. If that ticket already takes the traveller there and back around the OAS work, there is nothing to buy: **REFUSE**.

## 2. The class of travel

- Every ticket paid with the Organization's funds is **economy**, except for the Secretary General, the Assistant Secretary General and the Chair of the Permanent Council. Travelling with one of them does not change an adviser's class. The policy has no flight-duration rule: a long or overnight flight changes nothing.
- Another class needs a **Premium Fare Authorization Form approved by the Secretary General**. With it, book the cheapest fare in the cabin the form approves. A request for a higher cabin than the form approves gets the approved cabin.
- A form signed by anyone else (the Chief of Staff, a Director) is not yet approved: **HOLD** the cheapest fare in the cabin asked for, for the Secretary General.
- Without a form, book the lowest logical economy fare.
- Commissioners of the Inter-American Commission on Human Rights may have the full, refundable economy fare: book the cheapest refundable economy option.

## 3. The lowest logical fare

- Buy the lowest logical fare: the cheapest economy option among the nonstops and the connections that add no more than four hours to the fastest nonstop. Bag and other ancillary fees are left out.
- **Comparable options.** A preference (an airline, a nonstop) is booked when its fare is no more than $200 above the lowest logical fare; beyond that it needs additional justification.
- **Connections.** A cheaper connection is required when it saves **$200 or more** and adds no more than four hours to the one-way travel time. So a nonstop asked for is booked when the connection saves less than $200 (the connection is also accepted), and the connection is booked when it saves more. A saving of exactly $200 is both "not higher than $200" for the preference and "$200 or more" for the connection: **HOLD** either.
- **Personal days.** A date change for personal days needs the prior authorization of the Director or the Secretary, and the traveller pays the difference. Book the traveller's date when its lowest fare is no more than $200 above the working day's; otherwise book the working day's lowest fare.

## 4. Timeliness

The travel authorization should be signed at least 21 days before the travel date. A later one needs additional written approval from the duly authorized official in the requesting area (the Director or the Secretary): without it on file, **HOLD** the fare you would buy. The three senior officials are exempt.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's id from the `Option` column, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
