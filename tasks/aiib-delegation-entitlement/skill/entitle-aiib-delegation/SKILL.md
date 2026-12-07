---
name: entitle-aiib-delegation
description: Work out each delegation member's cabin entitlement, upgrade cost and trip approvers under the AIIB official-travel directive.
---

# Delegation entitlements under the AIIB travel directive

For every traveler of a delegation, work out the cabin the travel directive entitles them to, how far their requested cabin is above it and what they pay for that, who approves the trip, and whether the Budget Holder of the unit planning the trip must approve too.

You will usually have the staff directory (staff number, name, position title, grade, unit, and the staff number of the person each one reports to), the list of org units (each unit's head and Budget Holder), and the flights with their fares, often as the travel desk's quote. Apply the rules below to those facts. Ignore what travelers wish, claim, or say a host offered: the rules decide.

## Flight time

A traveler's flight time is the sum of the flight times of every leg of their own one-way itinerary. Connections and total travel time never count. Under four hours means fewer than 240 minutes; exactly 240 minutes counts as four hours.

## Senior roles

These people have a senior role:

- the President;
- every Vice President (a position title starting with "Vice President");
- the other members of the Executive Committee: the General Counsel, the Chief Financial Officer and the Chief Risk Officer;
- the head of the Complaints-resolution, Evaluation and Integrity Unit (CEIU), as the unit list names them.

Nothing else gives a senior role: not a grade (even Director General), not heading another unit, not reporting to the President.

## Entitled cabin

Take the first rule that applies:

1. A traveler with a senior role: business, even on a training trip.
2. A traveler attending a training course as a participant: economy.
3. Anyone else: business when the flight time is 240 minutes or more, economy when it is under 240.

No one is ever entitled to first class.

## Upgrades

The cabins, lowest first, are economy, business, first. The upgrade levels are the number of steps the requested cabin is above the entitled one, or 0 when the request is at or below the entitlement. Any upgrade is approved by the traveler's approving authority together with the head of their unit, and the traveler pays the difference: the fare of the requested cabin minus the fare of the entitled cabin, both on the traveler's own itinerary. Every request above the entitlement counts as a personal preference, whatever reason is given, so the traveler always pays it.

## Trip approver (Travel Approving Authority)

- A Vice President, or the head of a unit who reports directly to the President: the President.
- Anyone else: start from the person they report to and walk up the reporting chain to the first person of Manager grade or above. The grades, highest first: President, Vice President, Director General, Director, Manager (these five are Manager grade or above), Senior Professional, Professional, Associate.

## Budget Holder approval

When the traveler's own unit differs from the unit planning the trip, the planning unit's Budget Holder must also approve, a Vice President's trip included. When it is the same unit, no one does, even if the traveler is that Budget Holder.

## Output format

End your reply with `<answer>` on a line of its own, then one line per traveler, in any order, then `</answer>` on a line of its own. Each line is six fields separated by ` | `:

```
<traveler> | <entitled cabin> | <upgrade levels> | <traveler pays> | <trip approver> | <budget holder approver>
```

- `<traveler>`, `<trip approver>` and `<budget holder approver>` are names exactly as the staff directory writes them;
- `<entitled cabin>` is `economy` or `business`;
- `<upgrade levels>` is a whole number (`0`, `1` or `2`);
- `<traveler pays>` is the difference in US dollars with two decimals and no `$` or thousands separator (e.g. `1280.50`), or `-` when the upgrade levels are 0;
- `<budget holder approver>` is `-` when no Budget Holder approval is needed.

For example: `Jane Doe | economy | 1 | 1280.50 | John Roe | -`.
