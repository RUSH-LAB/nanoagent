---
name: book-university-flight
description: Book a Texas A&M University-Corpus Christi traveller's flight from the Concur search export, or say why it can't be booked, under the university's Travel Guidebook.
---

# Booking a university flight

Follow the university's travel policy in `policy.txt` beside this file: it decides whether the trip may be booked and which flight the university buys.

The request tells you about the traveller and the trip they want, including which account pays for it. Today is the day the request is written. The flight options come from the Concur search export, `search_results.csv`: one row per flight, an option's rows together (a connection has two or more), with its airline, cabin, fare, fare type, whether seats are left and whether it is the State Travel Management Program contract fare on each of its rows, and each flight's number. Dates and times are local to the airport.

Only an option with seats left that flies the trip asked for, on its day and in time for the business, can be booked. When several options comply with the policy, book the one that costs the university least; when several tie, any of them. Where the traveller asks for something the policy allows, such as a cabin, book that.

## Output format

Explain briefly what in the policy decided it, then end your reply with `<answer>`, one line, and `</answer>`, each on a line of its own. The line is `Booked: ` and the option's id from the search results, or `Refused: ` and every reason below that applies, separated by commas:

- `ELIGIBILITY`: the traveller or the trip is not covered by the policy at all;
- `FREQUENCY`: the trip comes too soon after a previous trip of the same kind;
- `DISTANCE`: the trip is too short for the policy to pay for a flight;
- `ADVANCE_PURCHASE`: the booking is too close to departure, which the policy does not allow;
- `APPROVAL`: an approval the policy requires is not given, other than one for the destination;
- `GROUP_TRAVEL`: too many travellers of a kind would be on the same flight;
- `DESTINATION`: the policy does not allow travel to the destination, or allows it only with an approval that is not given;
- `NO_COMPLIANT_FLIGHT`: none of the above, but no option in the search results meets the policy.

```
<answer>
Refused: FREQUENCY, APPROVAL
</answer>
```
