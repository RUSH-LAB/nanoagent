---
name: allocate-stock
description: Allocate a warehouse order from dated lots, first expiry first out, from the warehouse's lot inventory export, and say how much is short.
---

# Allocate an order first expiry first out

A warehouse planner names an item, how many units (cases, boxes) the order needs and the day it ships, and attaches the warehouse's lot inventory export. Tell them which lots to pick, how many from each, and how many the order is short.

## The export

One row per lot: `Item` (the item code), `Description`, `Lot`, `Received` (the day the lot came in), `Expiry Date` (the last day the lot may be shipped) and `On Hand` (units). The export covers every item in the warehouse: use only the rows of the item the planner means, matching their words to the description. A different pack size (1 L against 2 L, 250 ml against 500 ml) or form (gel against foam) is a different item.

## The rule

1. **Eligible lots.** A lot may ship if its expiry date is on or after the ship day: a lot expiring on the ship day itself still goes. A lot that expired before the ship day never ships, however much is on hand.
2. **Order.** Pick by expiry date, earliest first. This is first expiry first out, not first in first out: the received date plays no part. Lots expiring on the same day go in order of lot number, lowest first, whatever their order in the export.
3. **Take.** From each lot in turn take all of it, or only what the order still needs, until the order is filled. A lot nothing is taken from (it has 0 on hand, or the order was already filled) is not listed.
4. **Short.** What the eligible lots cannot cover is the shortage: 0 when the order is filled, the whole order when no lot is eligible.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one line per lot picked, in picking order, holding the lot number, a space and the units taken (for example `S2698 4`), then a line `Short: ` and the units short (`Short: 0` when the order is filled), then `</answer>` on a line of its own.
