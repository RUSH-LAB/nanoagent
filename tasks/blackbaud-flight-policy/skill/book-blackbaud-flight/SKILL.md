---
name: book-blackbaud-flight
description: Book a Blackbaud traveller's flight from the booking tool's search results, or say why it can't be booked, under the company's travel policy.
---

# Booking a Blackbaud flight

Follow the company's travel policy in `policy.txt` beside this file: it decides whether the trip may be booked and which flight the company buys.

The request tells you about the traveller and the trip they want. Today is the day the request is written. The flight options come from the booking tool's search results, `search_results.csv`: one row per flight, an option's rows together (a connection has two or more), with its airline, cabin (an upgradeable economy fare reads `Economy (upgradeable)`), fare, whether seats are left and whether the fare is refundable on each of its rows, and each flight's number, airports, local departure and arrival times and scheduled duration. Dates and times are local to the airport.

Only an option with seats left that flies the trip asked for can be booked. When several options comply with the policy, book the one that costs the company least; when several tie, any of them. Where the traveller asks for something the policy allows, such as a cabin, book that.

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
