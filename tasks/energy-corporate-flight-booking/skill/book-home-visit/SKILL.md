---
name: book-home-visit
description: Decide and book a return home visit flight for an energy-company employee on a temporary domestic assignment, under the assignment policy, or say why the policy refuses it.
---

# Return home visits on a temporary assignment

An employee on a U.S. temporary domestic assignment asks to fly home for a visit: from the assignment airport to the home airport on one day and back on another. You either book the one round-trip option the policy allows or refuse the visit with the policy's reason.

The request tells you the traveller, where the assignment is and where home is, the assignment's first and last day, whether the family stayed home or moved along, whether they still keep their home, when they last left on a home visit during this assignment, whether their manager approved this visit, the driving distance, and the days out and back. Today is the day the request is written. The flight options come from the booking tool's fare search (`fare_search.csv`): one row per flight, with the option's ticket type, cabin, refundability and total fare on each of its rows.

## Counting days

- The assignment's length counts its first and last day: last day minus first day, plus one.
- Days since the previous visit run from the day the last home visit left to the outbound day. With no visit yet in this assignment, count from the assignment's first day.
- Days before departure run from today to the outbound day.
- The outbound day is the local date at the assignment airport; the return day is the local date at the home airport.

## The policy, in order

The first rule the visit breaks gives the refusal; stop there.

1. The assignment lasts 91 to 365 days, both included. Otherwise it is a business trip, not a temporary assignment: `NOT_A_TDA`.
2. The traveller still keeps their home (a duplicate housing obligation). Otherwise `NO_DUPLICATE_HOUSING`.
3. A traveller whose family moved to the assignment (accompanied) gets no home visits: `ACCOMPANIED`.
4. The manager approved the visit. Otherwise `NO_MANAGER_APPROVAL`.
5. The driving distance is at least 400 miles (exactly 400 is fine). Otherwise they drive: `UNDER_400_MILES`.
6. The outbound day is on or after the assignment's first day and the return day on or before its last day. Otherwise `OUTSIDE_ASSIGNMENT`.
7. At least 28 days since the previous visit for a single traveller, at least 14 for one whose family stayed home (unaccompanied); exactly 28 or 14 is fine. Otherwise `TOO_SOON`.
8. The outbound day is at least 14 days after today (exactly 14 is fine). Otherwise `UNDER_14_DAYS_ADVANCE`.
9. Only an option that flies the visit (out from the assignment airport on the outbound day, ending at home; back from home on the return day, ending at the assignment airport) on one round-trip ticket, in economy, with a non-refundable fare may be booked. Two one-way tickets, business or first class and refundable fares never qualify. If none qualifies, `NO_COMPLIANT_FLIGHT`.
10. Book the qualifying option with the lowest total fare. When several tie for the lowest, any of them.

## Output format

Explain briefly which rule decided it, then end your reply with `<answer>`, one line, and `</answer>`, each on a line of its own. The line is `Booked: ` and the option's id, or `Refused: ` and the reason's code from the policy above:

```
<answer>
Refused: TOO_SOON
</answer>
```
