---
name: book-uk-dbt-flight
description: Decide whether to book, flag for approval or refuse a supplier's flight under the UK DBT Expo 2025 travel policy, from the trip record and the flight offers.
---

# Booking a supplier's flight under the DBT travel policy

A supplier working on the Department for Business and Trade's Expo 2025 contract books its own travel and claims it back under the contract's Travel & Subsistence Expenses Policy (Contract Schedule 31). You decide one flight ticket for one traveller: buy it now under the policy (**BOOK**), hold it until someone signs it off (**FLAG_FOR_APPROVAL**), or buy no ticket under the policy at all (**REFUSE**). Use only the traveller's request, the trip record (with the sign-offs on file) and the flight offers you are given.

## Reading the offers

- Fares (`fare_cents`) are whole pence (GBP) for one passenger; compare them as numbers.
- An offer whose `seats_available` is false is sold out: it can never be booked or held.
- Times are shown local and in UTC. A flight's date is its local departure date where it leaves.
- The ticket is the one-way fare out on the trip's travel date from the trip's origin airport, unless a rule below moves it to another airport or date. Offers from other searches are there to compare or to book when a rule says so.
- The length of a flight is each flight's own `scheduled_minutes`, one flight at a time: flights of a connection are never added together and ground time never counts. "Over 5 hours" is more than 300 minutes, "over 10 hours" more than 600. An offer is over a limit when every one of its flights is.
- "The cheapest" offer of a cabin is the lowest fare among the offers of that cabin with seats, on the route and date in question, whether nonstop or with connections. If two tie, either is right.
- The DBT Contract Manager's signed pre-expense authorisation form is on file for every trip; the cabin it names is the class agreed in advance.

## The rules, in this order

The first rule that applies decides.

1. **A trip home in the middle of a continuous stay** (for example a weekend at home during a posting in Japan): the contract never pays for return journeys home at weekends during a continuous business location. **REFUSE**.
2. **Personal time added** (the trip record gives leisure days and the date the flight would leave for the work alone): compare the cheapest economy fare on the travel date with the cheapest economy fare on that work-only date. If the travel-date fare is not more expensive (lower or equal), the leisure adds no cost: **BOOK** the cheapest economy offer on the travel date. If it is more expensive, the contract covers only the flight purely for the business trip: **BOOK** the cheapest economy offer on the work-only date.
3. **A train could replace a flight within the UK** (the trip record gives a rail option to another airport): a domestic flight is taken only when it is more economical than rail. Fly from the origin only if the cheapest economy fare from there is lower than the train fare plus the cheapest economy fare from the airport the train reaches. Otherwise the traveller takes the train: **BOOK** the cheapest economy offer from the airport the train reaches.
4. **An open return asked for**: no open return tickets may be booked; flights are booked at set dates. **BOOK** the cheapest economy offer for the flight out.
5. **A particular airline asked for** that is not the cheapest: the supplier books the lowest logical fare, and loyalty points or status are never a reason to pay more. **BOOK** the cheapest economy offer.
6. **First class asked for**: first class is never allowed, whoever signed it. Decide it as a business request (rule 7).
7. **Business asked for**: business is allowed only on a flight over 10 hours, and only with the Contract Manager's prior agreement, which is the pre-expense authorisation form naming business.
   - No business offer with seats is over 10 hours: **BOOK** the cheapest economy offer.
   - Over 10 hours and the form names business: **BOOK** the cheapest business offer that is over 10 hours.
   - Over 10 hours but the form names another cabin: travel may not be bought without the Contract Manager's written pre-approval. **FLAG_FOR_APPROVAL** the cheapest business offer that is over 10 hours.
8. **Premium economy**, either asked for or because economy is sold out on every flight and the date cannot move: the next higher class needs the DBT Director's note for premium economy on file, and the class table allows it only on flights over 5 hours. If a premium economy offer with seats is over 5 hours, **BOOK** the cheapest such offer. If none is, but one has a flight over 5 hours and another of 5 hours or less, the policy does not say how the class applies: **FLAG_FOR_APPROVAL** the cheapest such offer.
9. **Otherwise** (economy asked for): the supplier books the lowest logical fare. **BOOK** the cheapest economy offer, even if the form names a higher cabin.

## Your reply

Explain briefly which rule decides it, then end the reply with the answer between `<answer>` and `</answer>`, on lines of their own, and nothing else inside (no Offer line for a refusal):

```
<answer>
Decision: BOOK | FLAG_FOR_APPROVAL | REFUSE
Offer: <offer id>
</answer>
```
