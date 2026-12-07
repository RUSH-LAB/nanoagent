---
name: book-university-flight
description: Decide whether to book, hold or refuse one Texas A&M University-Corpus Christi traveller's flight under the university travel guidebook, from the request and the Concur search export.
---

# Booking a university flight

You decide one one-way flight ticket for a trip of Texas A&M University-Corpus Christi under its Travel Guidebook: buy it now (**BOOK**), hold it and buy nothing yet (**HOLD**), or buy nothing (**REFUSE**). Use only what the request tells you (who flies, from where to where, when and why, by when they must land, which account pays, what they ask for, the approvals given) and the search export. Every request that reaches you has its Concur travel request approved by the department head, and is booked in Concur or through the university's travel agency (CTP) unless it says otherwise.

## Reading the search export

Concur exports a search as a CSV file with one row per flight. Rows with the same `Option` are one one-way fare: airline, cabin, fare in US dollars, fare type, availability and contract mark repeat on each of its rows. `Departs` and `Arrives` are local times at each airport.

- `Contract` marks the fares of the airline holding the State Travel Management Program (STMP) contract for this city pair; when no row is marked, no airline holds one.
- An option that is **Sold out** never counts, and neither does one that lands after the latest time the traveller can arrive and still do the business (a 1 pm hearing that needs them there by 11:30 rules out a flight landing at 12:50).
- Compare fares exactly, to the cent. When the lowest fare is shared, every option at it is right: name them all.

## 1. Trips the university never buys

- A **personal** trip: REFUSE.
- **Student** travel charged to state funds (state funds never pay for student travel): REFUSE.
- Travel to **recruit students from outside Texas** charged to state funds (it must be paid from local funds): REFUSE. Recruiting Texas students may be paid from state funds, under section 2.

## 2. State funds

- The fare must come from the **STMP contract airline** if it has an economy seat: book its cheapest economy fare. When another airline's economy fare is lower, the guidebook can also be read as allowing the lower fare with the cost comparison Concur documents: name both, the contract fare and the lowest fare.
- If the contract airline has no economy seat, Concur documents the exception: book the lowest economy fare. With no contract airline on the route, book the lowest economy fare.
- Business or first class only when **no economy seat at all** can be bought: then book the contract airline's cheapest business fare. A business request while economy seats are left is declined: book economy as above.
- **Austin**: a state-funded trip to Austin for activities that involve obtaining or spending state or federal funds or that affect state or federal policy (testifying on an appropriations or funding request, for example) needs the **President/CEO's prior approval**. Without it on file, **HOLD** the fare the rules above pick.
- **Washington, D.C.**: the Office of State-Federal Relations and the President/CEO must be informed; that is a notice, not an approval.

## 3. Local or gift funds

- The STMP contract is not required: book the lowest economy fare.
- **Business** class is allowed with the appropriate **Vice President's prior approval** when it brings the university a benefit or a cost saving (a traveller who must go straight from an overnight flight into the business they travel for, such as a keynote or a hearing, is a benefit; wanting comfort alone is not), or for a medical necessity documented with Human Resources: book the cheapest business fare. With such a benefit but the Vice President's approval not yet on file, **HOLD** the cheapest business fare.
- A traveller booking outside CTP who wants a refundable fare needs the department head's prior approval: with it, book the cheapest refundable economy fare.
- A spouse's travel is paid only from local funds, with the President/CEO's prior written approval and a business purpose for their presence: book the lowest economy fare.

## 4. Federal sponsored research

- Federally funded travel must be on a **US airline** (Fly America Act); a lower fare is not an exception. Abroad, book the cheapest economy fare on a US airline, even when a foreign airline is cheaper.
- A business request on a federal award, even with the Vice President's approval: the guidebook allows business only under local funds and says such charges may not be allowable on sponsored research accounts, so **HOLD** the contract airline's cheapest business fare and its cheapest economy fare, both.

## Foreign trips

A foreign trip's travel request should be approved in advance; submitting it 30 days ahead is only recommended and changes nothing.

## Output format

Explain briefly which rule decides it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then one `Offer: <Option>` line for each option booked or held (none for a refusal, two when you name two options, in either order), then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
