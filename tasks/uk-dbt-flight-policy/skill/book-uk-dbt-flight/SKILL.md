---
name: book-uk-dbt-flight
description: Decide whether to book, flag for approval or refuse a supplier's flight under the UK DBT Expo 2025 travel policy, from the request log and the booking tool's search results.
---

# Booking a supplier's flight under the DBT travel policy

A supplier working on the Department for Business and Trade's Expo 2025 contract books its own travel and claims it back under the contract's Travel & Subsistence Expenses Policy (Contract Schedule 31). Requests come in batches: the request log's export, one row per traveller, and the booking tool's export of the searches for all of them. For each traveller you decide one flight ticket: buy it now under the policy (**BOOK**), hold it until someone signs it off (**FLAG_FOR_APPROVAL**), or buy no ticket under the policy at all (**REFUSE**). Use only the request log (with the authorisations on file) and the search results you are given, and decide each traveller on their own through the four steps below, in order.

## The request log

Each row gives the traveller, the trip's `From` and `To` airports, the `Travel date`, the `Purpose` and the traveller's `Request` in their own words. Read the request for: the cabin they ask for; any airline they want; whether they want an open return; whether their date is fixed or could move to another day; any days of their own added to the trip, with the date they would fly for the work alone (the work-only date); and any train they could take instead of their first flight, with its fare and when it reaches the airport (local time). `Pre-expense authorisation` is the cabin agreed in advance on the DBT Contract Manager's signed pre-expense authorisation form, which is on file for every trip. `Director's authority` is the cabin a DBT Director's note gives authority for, and is empty when there is no such note.

## Reading the search results

The booking tool exports the searches as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare for one passenger: its airline, cabin, fare in pounds, availability and refundability repeat on each of its rows. `Departs` and `Arrives` are local times at each airport, and `Duration` is that flight's scheduled time.

- Compare fares exactly, to the penny.
- An option that is **Sold out** is never booked or held, and never counted anywhere below: not as the cheapest, not as a quote.
- An option flies from its first flight's `From` to its last flight's `To`.
- An option's date is the local departure date of its first flight, where it leaves. Never use the UTC date for this.
- The length of a flight is each flight's own `Duration`, one flight at a time: flights of a connection are never added together and ground time never counts. "Over 5 hours" is more than 5h 00m, "over 10 hours" more than 10h 00m; exactly 5 or 10 hours is not over. An option is over a limit only when every one of its flights is.
- "The cheapest" option of a cabin on a route and date is the one with the lowest fare among the options of that cabin, route and date that have seats, nonstop or with connections. If fares are equal, the one with fewer flights wins, then the one leaving earlier (local time).

## Step 1: trips the contract never pays

A trip home in the middle of a continuous stay (for example a few days at home during a posting in Japan, flying back out afterwards): the contract never pays for return journeys home at weekends during a continuous business location. **REFUSE**, and stop.

## Step 2: where and when the ticket flies

Start from the trip's origin, destination and travel date, then apply each of these that the request shows, in this order:

1. **Personal time** (days of the traveller's own added before or after the work): compare the cheapest economy fare on the travel date with the cheapest economy fare on the work-only date, on the same route, whatever cabin was asked for. If the travel-date fare is higher, the contract covers only the flight purely for the business trip: the ticket moves to the work-only date. Otherwise (lower or equal) the leisure adds no cost and the ticket stays on the travel date.
2. **A train could replace a domestic flight** (a train the traveller could take instead of their first flight): a domestic flight is taken only when it is more economical than rail. From the airport the train reaches, only flights leaving at least 120 minutes after the train arrives can be caught; the others are never counted, here or later. On the ticket's date, keep the trip's origin only if its cheapest economy fare is lower than the train fare plus the cheapest economy fare of a flight that can be caught from the airport the train reaches. Otherwise the ticket flies from the airport the train reaches.
3. **An open return asked for**: no open return tickets may be booked; flights are booked at set dates. The ticket is the one-way flight out; nothing else changes.

A particular airline asked for never matters: the supplier books the lowest logical fare, and loyalty points or status are never a reason to pay more.

## Step 3: the cabin and the offer

Decide on the ticket's route and date from Step 2.

1. **First class asked for**: first class is never allowed, whoever signed it. Decide it as a business request (item 2).
2. **Business asked for**: business is allowed only on a flight over 10 hours, and only with the Contract Manager's prior agreement, which is the pre-expense authorisation naming business.
   - No business offer with seats is over 10 hours: go to economy (item 4).
   - Over 10 hours and the pre-expense authorisation names business: **BOOK** the cheapest business offer that is over 10 hours, then Step 4.
   - Over 10 hours but the pre-expense authorisation names another cabin: travel may not be bought without the Contract Manager's written pre-approval. **FLAG_FOR_APPROVAL** the cheapest business offer that is over 10 hours, and stop.
3. **Premium economy**, either asked for, or because economy was asked for, no economy offer on the ticket's route and date has seats, and the date cannot move: the next higher class needs the authority of the DBT Director (a Director's authority for premium economy), and the class table allows it only on flights over 5 hours.
   - A premium economy offer with seats is over 5 hours, and the Director's authority for it is on file: **BOOK** the cheapest premium economy offer that is over 5 hours, then Step 4.
   - One is over 5 hours, but no Director's authority for premium economy is on file: **FLAG_FOR_APPROVAL** the cheapest premium economy offer that is over 5 hours, and stop.
   - None is over 5 hours, but one has a flight over 5 hours and another of 5 hours or less: the policy does not say how the class applies. **FLAG_FOR_APPROVAL** the cheapest such offer, and stop.
   - Otherwise: go to economy (item 4).
4. **Economy** (asked for, or from an item above): the supplier books the lowest logical fare, even if the pre-expense authorisation names a higher cabin. **BOOK** the cheapest economy offer, then Step 4. If no economy offer on the ticket's route and date has seats: when the date can move, **BOOK** the cheapest economy offer on that route on any date in the search results, then Step 4; when it cannot, no ticket is allowed: **REFUSE**.

## Step 4: three quotes

Suppliers must obtain three quotes for all air travel to show the booking is the most economical option. A **BOOK** stands only if the search results hold, on the booked offer's route and date and in its cabin, options with seats from at least three different airlines, the booked one included, whatever their length or number of flights (from the airport a train reaches, only flights that can be caught). With fewer, the decision is **FLAG_FOR_APPROVAL** the same offer.

## Output format

Explain briefly how the steps decide each traveller, then end the reply with the answer between `<answer>` and `</answer>`, on lines of their own, holding one line per traveller, in the order of the request log, and nothing else: the traveller's name exactly as in `Traveller`, a colon, the decision and, unless it is a refusal, the option's `Option` code. For example:

```
<answer>
Jane Doe: BOOK AB12-CD34
John Smith: FLAG_FOR_APPROVAL EF56-GH78
Ann Lee: REFUSE
</answer>
```
