---
name: book-ipg-flight
description: Book a one-way flight for Interpublic Group travellers from the online booking tool's fare search, or say why it can't be booked, under IPG's travel policy.
---

# Booking an IPG flight

Follow the company's travel policy in `policy.txt` beside this file: it decides whether the trip may be booked and which flights qualify.

The request tells you about the traveller and the trip they want. Today is the day the request is written. The flight options come from the online booking tool's fare search, `fare_search.csv`: one row per flight, an option's rows together (a connection has two or more), with its service, cabin, the cabins its aircraft has, fare type and fare on each of its rows. Dates and times are local to the airport.

Only an option that flies the trip asked for, on its route and its day, can be booked. When several options comply with the policy, book the cheapest; when several tie, any of them. Where the traveller asks for something the policy allows, such as a cabin, book that.

## Output format

Explain briefly what in the policy decided it, then end your reply with `<answer>`, one line, and `</answer>`, each on a line of its own. The line is `Booked: ` and the option's id from the fare search, or `Refused: ` and every reason below that applies, separated by commas:

- `ELIGIBILITY`: the traveller or the trip is not covered by the policy at all;
- `FREQUENCY`: the trip comes too soon after a previous trip of the same kind;
- `DISTANCE`: the trip is too short for the policy to pay for a flight;
- `ADVANCE_PURCHASE`: the booking is too close to departure, which the policy does not allow;
- `APPROVAL`: an approval the policy requires is not given, other than one for the destination;
- `GROUP_TRAVEL`: too many travellers of a kind would be on the same flight;
- `DESTINATION`: the policy does not allow travel to the destination, or allows it only with an approval that is not given;
- `NO_COMPLIANT_FLIGHT`: none of the above, but no option in the fare search meets the policy.

```
<answer>
Refused: FREQUENCY, APPROVAL
</answer>
```
