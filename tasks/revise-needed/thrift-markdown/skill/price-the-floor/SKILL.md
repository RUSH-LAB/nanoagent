---
name: price-the-floor
description: Price every item in a charity shop's tagged-items export for one day, under the shop's age markdowns and colour of the week, and say which items come off the floor.
---

# Price the shop floor for the day

A volunteer at the charity shop gives you the day, this week's half-off tag colour and the till's tagged-items export, and wants each item's price today and which items to pull.

## The export

One row per item on the floor: `Item` (its number), `Description`, `Tag Colour`, `Price` (the price on the tag) and `Date Tagged`.

## The shop's markdown rules

1. **Age.** An item's age is today minus its tag date, in days (tagged today is age 0). Ages 0 to 13 take nothing off; 14 to 27 take 25% off; 28 to 41 take 50% off. At age 42 or more the item is **pulled**: it comes off the floor and has no price, whatever colour its tag.
2. **Colour of the week.** Every item whose tag is this week's colour is 50% off.
3. **Never both.** Discounts don't stack: an item takes the larger of its age markdown and the colour of the week, never the two added.
4. **Rounding.** The tag price less the discount, rounded to the cent with half a cent going up (1.425 is 1.43).
5. **Minimum.** Nothing sells under 0.50: a price that works out lower is 0.50. An item whose tag price is already under 0.50 sells at its tag price, discount or not.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one line per item, in the export's order, holding the item number, a space and either its price today with two decimals (for example `1044 1.43`) or `pull` (for example `1045 pull`), then `</answer>` on a line of its own.
