---
name: plan-a-meal
description: Pick the best dishes and servings for one breakfast, lunch or dinner from a recipe book and pantry, meeting nutrition limits and a diet.
---

# Planning a meal

Someone wants one meal (breakfast, lunch or dinner) chosen from their recipe book: which dishes to make and how many servings of each, so that the meal meets their nutrition limits and their diet, can be cooked from what is in their pantry, and is the best meal by the rules below. Use only the files and goals you are given.

## The inputs

**`ingredients.csv`**: one row per ingredient. `kcal`, `protein_g`, `carbs_g`, `fat_g`, `fiber_g`, `sodium_mg` and `cost_cents` are all **per 100 g** of the ingredient. `tags` lists, separated by spaces, what the ingredient contains (`meat`, `poultry`, `fish`, `shellfish`, `gelatin`, `animal_rennet`, `dairy`, `egg`, `honey`, `gluten`, `tree_nut`, `peanut`, `soy`, `sesame`); an empty cell means none of them.

**`units.csv`**: how many grams one unit of an ingredient weighs (`ingredient`, `unit`, `grams`), for example one `piece` of egg, one `tbsp` of olive oil or one `ml` of milk. The weight belongs to that ingredient: one tbsp of honey and one tbsp of olive oil weigh different amounts.

**`pantry.csv`**: how many grams of each ingredient are on hand (`ingredient`, `on_hand_g`). An ingredient not listed has 0 g on hand.

**`recipes.json`**: a list of recipes, each with a `name`, a `kind` and `ingredients`, each ingredient an `item`, an `amount` and a `unit`, and sometimes `"optional": true`.

- A **dish** (`kind` `dish`) is what can be served. Its ingredients are for **one serving**. It has `meals`, the meals it can be served at, and `rating`, how much the household likes it.
- A **component** (`kind` `component`) is a sauce, dressing or base made in a batch and used inside other recipes; it is never served on its own. Its ingredients are for the **whole batch**, which makes `makes` servings.
- An `item` is an ingredient of `ingredients.csv` or a component. An ingredient's `amount` is in grams when its `unit` is `g`; any other unit is converted to grams with `units.csv` (amount times the grams of one unit of that ingredient). A component's `amount` is in servings of it (`unit` `serving`). A component may itself use other components.
- An **optional** ingredient is a garnish the cook leaves out. It counts for nothing: not for the diet, the nutrition, the cost or the pantry.

**The goals**, from `goals.json` when the workspace has one, otherwise from the person's message: the `meal`; the `diet`, a list of the diets below that all apply; `max_dishes`, the most different dishes the meal may have; `max_servings_per_dish`; and `nutrients`, limits on the meal's totals, each a `min` (the total must be at least this), a `max` (at most this) or both. A message says the same things in words.

## Step 1: the dishes allowed

A dish is allowed only if:

- its `meals` include the meal asked for, and
- none of its ingredients carries a tag that one of the diets excludes. This counts every ingredient the dish contains: those listed in the dish itself and those inside every component it uses, at any depth (optional ingredients never count).

What each diet excludes:

| Diet | Excludes the tags |
|---|---|
| vegetarian | meat, poultry, fish, shellfish, gelatin, animal_rennet |
| vegan | meat, poultry, fish, shellfish, gelatin, animal_rennet, dairy, egg, honey |
| pescatarian | meat, poultry, gelatin |
| dairy-free | dairy |
| egg-free | egg |
| gluten-free | gluten |
| nut-free | tree_nut, peanut |
| soy-free | soy |
| sesame-free | sesame |

Judge only by the tags, never by a dish's or ingredient's name.

## Step 2: what one serving of a dish holds

Each nutrient of one eaten serving of a dish is the sum over its ingredients:

- an ingredient used in `g` grams gives `g / 100` times its row's values;
- one eaten serving of a component holds its whole batch divided by its `makes`, and a recipe using `a` servings of it gets `a` times that.

## Step 3: what a meal takes from the pantry, and what it costs

A meal is a choice of between 1 and `max_dishes` different allowed dishes, each served a whole number of servings from 1 to `max_servings_per_dish`.

Components are cooked in **whole batches**. For each component, add up the servings of it the meal needs: from every serving of every dish, and from every batch of any other component that uses it. Then cook the smallest whole number of batches that gives at least that many servings. A batch is always cooked whole, so it takes its full ingredient amounts from the pantry even when part of it is left over; and a batch of a component that uses another component needs that one's servings in turn.

The meal takes from the pantry, for each ingredient: the grams listed directly in each dish's recipe times that dish's servings, plus the grams listed directly in each component's recipe times the batches of it cooked. A component's ingredients reach the pantry only through its batches, never a second time through the servings that use it. The meal can be cooked only if, for every ingredient, what it takes is at most `on_hand_g`.

The meal's **cost** is the cost of everything it takes from the pantry: for each ingredient, the grams taken divided by 100 times `cost_cents`.

## Step 4: the meals that qualify

A meal qualifies when it can be cooked from the pantry and every nutrition limit holds. Its total of each nutrient is the sum over its dishes of servings times one eaten serving's value (Step 2; leftovers of a batch are not eaten). Each total must be at least its `min` and at most its `max`; a total exactly equal to a limit meets it. Work exactly, without rounding; if you use floating-point numbers, treat values within 0.000001 of each other as equal.

## Step 5: the best meal

Among the meals that qualify:

1. **The highest score.** A meal's score is the sum of the `rating` of each dish it serves. A dish counts its rating once, however many servings of it are served.
2. **Then the lowest cost.**

If several meals are still tied on both, any of them is right. Check every qualifying meal: the dishes with the best ratings or the most nutrients do not always make the best meal. If no meal qualifies, the answer is that there is no plan.

## Your reply

Explain briefly which dishes were excluded and why, and how you found the best meal, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding one line per dish served, in any order: the dish's name exactly as in `recipes.json`, a colon and its number of servings. For example:

```
<answer>
Tomato soup: 2
Green salad: 1
</answer>
```

If no meal qualifies, the answer holds only the line `No plan`:

```
<answer>
No plan
</answer>
```
