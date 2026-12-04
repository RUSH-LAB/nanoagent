---
name: energy-corporate-flight-booking
description: Decide and book a round-trip return home visit for an energy-company employee on a temporary domestic assignment, under the assignment policy.
---

# Return home visits on a temporary assignment

An employee on a U.S. temporary domestic assignment asks for a home visit: fly from the assignment airport to the home airport on one day and back on another. Either refuse it with the policy's reason or book the one round-trip offer the policy allows.

## What you need

From the request: the traveller, the assignment airport and the home airport, the assignment's first and last day, the family status (single; unaccompanied, meaning the family stays at home; or accompanied, meaning the family moved to the assignment), whether they still keep their home (a duplicate housing obligation), the day they last left on a home visit during this assignment (or none yet), whether their manager approved this visit, the driving distance between the two places in miles, the outbound and return days, and today's date (the booking date). The flight offers come from a fare search the person gives you.

## Counting days

- The assignment's length counts its first and last day: last day minus first day, plus one.
- Days since the previous visit: from the last home visit to the outbound day. With no visit yet in this assignment, count from the assignment's first day.
- Days before departure: from today to the outbound day.
- The outbound day is the local date at the assignment airport; the return day is the local date at the home airport.

## The rules, in order

The first rule the visit breaks gives the refusal; stop there.

1. The assignment lasts 91 to 365 days, both included. Otherwise `NOT_A_TDA` (it is a business trip).
2. The traveller still keeps their home. Otherwise `NO_DUPLICATE_HOUSING`.
3. An accompanied traveller gets no home visits: `ACCOMPANIED`.
4. The manager approved the visit. Otherwise `NO_MANAGER_APPROVAL`.
5. The driving distance is at least 400 miles (exactly 400 is fine). Otherwise `UNDER_400_MILES`: they drive.
6. The outbound day is on or after the assignment's first day and the return day on or before its last day. Otherwise `OUTSIDE_ASSIGNMENT`.
7. At least 28 days since the previous visit for a single traveller, at least 14 for an unaccompanied one (exactly 28 or 14 is fine). Otherwise `TOO_SOON`.
8. The outbound day is at least 14 days after today (exactly 14 is fine). Otherwise `UNDER_14_DAYS_ADVANCE`.
9. Only an offer that flies the visit (its outbound starts at the assignment airport on the outbound day, local time, and ends at home; its return starts at home on the return day and ends at the assignment airport) and is a `ROUND_TRIP` ticket, in `ECONOMY`, not refundable may be booked. Two one-way tickets, business or first class and refundable fares never qualify. If none qualifies, `NO_COMPLIANT_FLIGHT`.
10. Book the qualifying offer with the lowest total fare. When several tie for the lowest, any of them is fine.

## Your reply

Explain briefly which rule decided it, then end with exactly one of these lines:

```
Booked: <offer id>
Refused: <reason>
```

where `<reason>` is one of the codes above, e.g. `Refused: TOO_SOON`.
