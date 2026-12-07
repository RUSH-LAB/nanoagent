---
name: book-fedex-office-flight
description: Decide whether to book, hold for approval or refuse a FedEx Office team member's flight under the company's travel policy, from the request and the booking tool's search results.
---

# Booking a flight under FedEx Office's travel policy

You handle one traveller's flight request for FedEx Office's travel desk. Use only what the request tells you and the booking tool's search results. The request tells you who flies (a team member, a supplier, a business guest, or a team member's spouse or family) and their rank (Vice President and above: Senior Vice President, Executive Vice President, CEO; below it Managing Director, Director, Senior Manager, Manager and others); where they are based; where, when and why they fly; what they ask for (the cabin, a nonstop, an airline, whether they will pay a difference themselves, and the day the work needs them if they want to fly another day); any physical or health condition affecting seating on file; approvals already given (who signed, for what: the trip, a first-class certification, a policy exception, and whether a certification is on file with the travel agency); and colleagues on the same trip already ticketed, with their rank, flight and cabin. Decide one of:

- **BOOK** an offer: the company buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until someone signs it off, or because the policy's words leave the answer open;
- **REFUSE**: the company buys no ticket for this request.

## Reading the search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare: its airline, cabin, fare in US dollars, availability and refundability repeat on each of its rows. `Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time. An option with one row is a nonstop; with two, a one-connection fare.

- An option that is **Sold out** is never booked or held.
- An option's **elapsed time** runs from its first departure to its last arrival, ground time included (mind the time zones).

## The rules, in order

1. **A supplier or business guest**: the company does not buy their tickets. **REFUSE**.
2. **A spouse or family member**: their travel is the team member's own cost (unless it was communicated in advance for a company-sponsored event). **REFUSE**.
3. **The lowest logical coach airfare** is the cheapest economy option with seats, with this for connections: a one-connection fare is to be accepted when it saves **more than $150** over the cheapest nonstop and does not delay the travel by **more than two hours** (judged on the arrival time and on the elapsed time); then it is the lowest fare even if the traveller prefers the nonstop. A traveller who asks for the nonstop when the cheaper connection fails that test may have either. The airline the traveller wants never matters: airfare is not reimbursed when someone insists on an airline. Booking 14 days ahead is something to attempt, not a ban.
4. **Personal days** (the traveller flies on another day than the work needs, for personal plans): the company pays the least expensive business-only fare, and any extra is the traveller's. When they pay the difference, **BOOK** the cheapest economy fare on the day they choose.
5. **First class asked for.** Only Vice Presidents and above may fly first: **BOOK** the cheapest first-class offer. Otherwise:
   - A physical need on file with a first-class certification sent to the travel agency: approved by a Vice President or higher, **BOOK** the cheapest first; signed by someone lower, **FLAG_FOR_APPROVAL** the cheapest first for the VP.
   - The traveller pays the difference above the best coach fare: **BOOK** the cheapest first (first class on the flight of the lowest coach fare is fine too).
   - A policy exception signed by the department's Managing Director, for under $10,000: **BOOK** the cheapest first.
   - Otherwise **BOOK** the lowest logical coach airfare. Travelling with someone who may fly first, even to hold a meeting in flight, does not let a team member upgrade.
6. **Business asked for.** "Business class may be used for international travel, if actual flying time is more than 6 hours, not including connections or layovers."
   - *Domestic* (both airports in the traveller's home country; Hawaii and Alaska are in the US): no business, however long the flight. **BOOK** the lowest logical coach airfare.
   - *More than 6 hours* is strict: 360 minutes is not more. If one flight of the options alone is over 360 minutes, it is over. If the flights added together are 360 minutes or less, it is not. A connection whose flights add up to over 360 but none alone is over depends on whether "not including connections" leaves out the connecting flights, which the policy does not say: **FLAG_FOR_APPROVAL** the cheapest business offer.
   - From the US to Canada over 6 hours: the policy does not say whether Canada is "international travel" here. **FLAG_FOR_APPROVAL** the cheapest business offer.
   - International and over 6 hours: **BOOK** the cheapest business offer. Not over: **BOOK** the lowest logical coach airfare.
7. **Economy asked for**: **BOOK** the lowest logical coach airfare.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's `Option` code, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
