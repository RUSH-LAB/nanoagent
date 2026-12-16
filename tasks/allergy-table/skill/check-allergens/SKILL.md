---
name: check-allergens
description: Work out which dishes on a restaurant's menu are safe for a guest's allergies from the recipes, the supplier emails and the kitchen's records.
---

# Which dishes are safe tonight

A guest has allergies and the kitchen needs to know, dish by dish, what they can eat. Getting this wrong can put
someone in hospital, so trace every ingredient to what is really in the kitchen today. The menu's own descriptions
leave things out: go by the recipes.

## What is in a dish

- The recipe book lists what goes into each dish. An ingredient that has its own entry in the book is made in house, so
  look inside it too, however many layers down. Anything without an entry is bought in.
- The recipe changes, applied in date order, override the book. `X: A out, B in.` swaps one ingredient for another in
  X, `X: add A.` adds one and `X: leave out A.` removes one. A change to a house preparation changes every dish that
  uses it.

## Which product is in use

- The opening log is what counts. The product in use for an ingredient is the last one opened for it. A delivery that
  has arrived but has not been opened is not in use yet.
- The tub in use came from the last delivery of that product on or before the day it was opened.

## What the product contains

- Suppliers state a product's allergens in their emails, under `Product:`. Each statement applies to deliveries from
  the date it gives. Use the statement with the latest such date that is on or before the delivery the tub came from.
  A change announced for later deliveries does not touch an earlier tub.
- If two statements give the same date, the one in the later email corrects the earlier.
- Lines quoted from an older email (starting `>`) are history, not statements.
- `May contain` counts the same as `Contains`.

## The fryer

Ingredients marked `(fried)` are cooked in one shared fryer. A dish with a fried ingredient also carries every allergen
of every fried ingredient in every other dish on the menu. Sauces and sides not marked `(fried)` never go in the oil.

## Verdicts

Judge each allergy separately, for every dish on the menu. Dairy means milk. Nuts means tree nuts; peanuts are their
own allergen.

- `safe`: nothing in the dish carries the allergen.
- `without X`: every source of the allergen is inside ingredients of the dish marked `(can be left off)`, so the dish is
  safe without them. X is the names of the ones to leave off. Leaving something off never removes what the fryer adds.
- `not safe`: anything else.

## Output format

End your reply with `<answer>`, then one line per allergy and dish, then `</answer>`, each tag on a line of its own.
Take the allergies in alphabetical order, and within each the dishes in menu order. Each line has four parts separated
by ` | `:

`allergy | dish | verdict | because of`

- `allergy` is the allergen's name, written exactly as one of: celery, crustaceans, eggs, fish, gluten, milk,
  molluscs, mustard, nuts, peanuts, sesame, soya.
- `dish` is the dish's name as the menu writes it.
- `verdict` is `safe`, `not safe`, or `without X`, with several X separated by commas in alphabetical order.
- `because of` is every bought ingredient that brings the allergen to the dish, including through the fryer, by the
  name the recipes use, in alphabetical order, separated by commas. A safe dish has `none`.

For example:

<answer>
sesame | Green salad | without seed mix | pumpkin seed blend
sesame | Lentil soup | safe | none
</answer>
