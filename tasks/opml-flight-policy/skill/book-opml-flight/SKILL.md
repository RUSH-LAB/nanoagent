---
name: book-opml-flight
description: Decide whether to book, hold for approval or refuse an Oxford Policy Management (OPM) traveller's flight under the OPM Travel Policy, from the request and the booking tool's search results.
---

# Booking a flight under OPM's travel policy

You handle one traveller's flight request for Oxford Policy Management's travel desk, under the OPM Travel Policy (March 2024, version 4.0). Use only what the message tells you and the booking tool's search results. The message tells you who flies (OPM staff or a subcontractor, and whether they sit on the Board or the Senior Management Team), where they live and work, where, when and why they fly and when they come back; whether it is project travel (and which client or donor funds the project, and what cabin its contract provides for) or corporate travel; for a subcontractor, when their contract ends; when the request went in and the day you book; what they ask for (the cabin, a nonstop, any fare budget the project set, any Eurostar quote); and the approvals on file (who signed, and for what: the trip and its costs, a cabin above economy, or urgent travel). Decide one of:

- **BOOK** an offer: OPM buys that ticket now;
- **FLAG_FOR_APPROVAL** an offer: hold it until someone signs it off, or because the policy's words leave the answer open;
- **REFUSE**: OPM buys no ticket for this request.

## Reading the search results

The booking tool exports a search as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare: its airline, cabin, fare in pounds, availability and refundability repeat on each of its rows. `Departs` and `Arrives` are local times. An option with one row is a nonstop; with more, a connection.

- An option that is **Sold out** is never booked or held.
- **Flexible economy** is an economy option marked refundable (changed or refunded without a fee). An economy option that is not refundable is a restricted saver fare: OPM does not buy saver fares.

## The rules, in order

1. **Not Travel.** Personal travel is never paid from OPM's account or project funds, and a flight between where the traveller lives and where they normally work is a commute, not Travel: **REFUSE**.
2. **Subcontractors** must have a valid contract covering the whole trip, to the day they come back. A contract that ends before the trip does, with no extension on file: **REFUSE**.
3. **The fare.** Book the most cost-effective route: the cheapest flexible economy option. A traveller who asks for a nonstop may have the cheapest flexible nonstop when its fare is within the budget the project set for the fare, instead of a cheaper connection; over the budget, book the cheapest flexible economy option.
4. **USAID projects**: US Flag Carrier Rules apply, so only US airlines (American Airlines, Delta Air Lines, United Airlines, Alaska Airlines, JetBlue, Southwest Airlines) count, even when a foreign airline is cheaper. All travel on a USAID project must be approved in writing in advance by the client; without that approval on file, **FLAG_FOR_APPROVAL** the fare the trip would otherwise get.
5. **Cabins above economy.**
   - *Project travel*: flexible economy, unless the client contract expressly provides for the cabin asked for, or the client or donor has given specific written approval of it; then **BOOK** the cheapest option in that cabin. Otherwise the cheapest flexible economy fare.
   - *Corporate travel*: the CFO's approval is required before a premium economy or business booking. A Board or Senior Management Team member with the CFO's approval: **BOOK** the cheapest option in that cabin. Other staff without it: the cheapest flexible economy fare. Other staff with the CFO's approval: the policy permits a class above economy only to the Board and the Senior Management Team, so whether the CFO's approval is enough is open: **FLAG_FOR_APPROVAL** the cheapest option in that cabin.
6. **Notice.** Travel requests must be submitted at least five days before travel, counted in calendar days from the day the request went in to the day of the flight: exactly five days is in time. Under five days, urgent travel needs the TSSM's approval; without it on file, **FLAG_FOR_APPROVAL** the fare the trip would otherwise get.
7. **Eurostar.** Between the UK and the EU, the train is used where it is cheaper than the flight; a quoted train fare above the flight's leaves the flight.
8. Otherwise, with the manager's approval of the trip and its costs on file (the project manager for project travel, the line manager for corporate travel): **BOOK** the fare the rules above give.

## Output format

Explain briefly which rules decide it, then end your reply with `<answer>` on a line of its own, then `Decision: BOOK`, `Decision: FLAG_FOR_APPROVAL` or `Decision: REFUSE`, then, unless you refuse, `Offer: ` and the option's `Option` code, then `</answer>` on a line of its own:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
