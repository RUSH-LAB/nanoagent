---
name: entitle-aiib-delegation
description: Work out each delegation member's cabin entitlement, upgrade cost and trip approvers under the AIIB official-travel directive, saved as entitlements.csv.
---

# Delegation entitlements under the AIIB travel directive

For every traveler of a delegation, work out the cabin they are entitled to, how far their requested cabin is above it and what they pay for that, who approves the trip, and whether the planning unit's Budget Holder must approve too. Apply the rules below to the facts (org chart, units, itineraries, fares); ignore what the delegation wishes, claims or says a host offered.

## Flight time

A traveler's flight time is the sum of the in-air minutes of every leg of their own one-way itinerary. Layovers and total elapsed time never count. Under four hours means fewer than 240 minutes; exactly 240 counts as four hours.

## Entitled cabin

Take the first rule that applies:

1. Senior role President, Vice President, Executive Committee member or head of the CEIU: business (even on a training trip).
2. Attending a training course as a participant: economy.
3. Otherwise business at 240 minutes or more, economy under 240.

Only an explicit senior role counts: a high grade (even Director General), heading a unit or reporting to the President never gives rule 1. No one is ever entitled to first.

## Upgrades

The ladder is economy < business < first. Upgrade levels = the requested cabin's step minus the entitled cabin's step, or 0 when the request is at or below the entitlement. Any upgrade must be approved by the traveler's approving authority with the head of their unit, and the traveler pays the difference: the fare of the requested cabin minus the fare of the entitled cabin on their own itinerary. Every request above the entitlement counts as a personal preference, whatever reason is given.

## Trip approver (Travel Approving Authority)

- A Vice President (senior role), or the head of a unit who reports directly to the President: the President.
- Anyone else: walk up from the person they report to, along the reporting chain, to the first person of Manager grade or above. The grades, highest first: president, vice president, director general, director, manager (these five are Manager grade or above), senior professional, professional, associate.

## Budget Holder approval

When the traveler's own unit differs from the unit planning the trip, the planning unit's Budget Holder must also approve (a Vice President too). When it is the same unit, no one, even if the traveler is that Budget Holder.

## The result

Save `entitlements.csv` in the working folder with one row per traveler, in the delegation's order, and this header:

```
traveler,entitled_cabin,upgrade_levels,traveler_pays,trip_approver,budget_holder_approver
```

`traveler`, `trip_approver` and `budget_holder_approver` are person ids; `entitled_cabin` is `economy` or `business`; `upgrade_levels` is a whole number; `traveler_pays` is the difference in dollars with two decimals and no `$` or thousands separator (e.g. `1280.50`), empty when there is no upgrade; `budget_holder_approver` is empty when not needed.
