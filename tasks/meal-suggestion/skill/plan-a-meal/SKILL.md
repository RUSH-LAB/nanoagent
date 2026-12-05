---
name: plan-a-meal
description: Pick the best dishes and servings for one breakfast, lunch or dinner from a recipe book, meeting nutrition limits and a diet.
---

# Planning a meal

Someone wants one meal (breakfast, lunch or dinner) chosen from their recipe book: which dishes to make and how many servings of each, so that the meal meets their nutrition limits and their diet, and is the best meal by the rules below. Use only the files and goals you are given.

## The inputs

**`ingredients.csv`**: one row per ingredient. `kcal`, `protein_g`, `carbs_g`, `fat_g`, `fiber_g`, `sodium_mg` and `cost_cents` are for `per` of the ingredient's `unit` (for example `per` 100 and `unit` g: the values are for 100 g). `tags` lists, separated by spaces, what the ingredient contains (`meat`, `poultry`, `fish`, `shellfish`, `gelatin`, `animal_rennet`, `dairy`, `egg`, `honey`, `gluten`, `tree_nut`, `peanut`, `soy`, `sesame`); an empty cell means none of them.

**`recipes.json`**: a list of recipes, each with a `name`, a `kind` and `ingredients`, each ingredient an `item`, an `amount` and a `unit`.

- A **dish** (`kind` `dish`) is what can be served. Its ingredients are for **one serving**. It has `meals`, the meals it can be served at, and `rating`, how much the household likes it.
- A **component** (`kind` `component`) is a sauce, dressing or base made in a batch and used inside other recipes; it is never served on its own. Its ingredients are for the **whole batch**, which makes `makes` servings.
- An `item` is either an ingredient of `ingredients.csv`, its `amount` in that ingredient's `unit`, or a component, its `amount` in servings of that component (`unit` `serving`). A component may itself use other components.

**The goals**, from `goals.json` when the workspace has one, otherwise from the person's message: the `meal`; the `diet`, a list of the diets below that all apply; `max_dishes`, the most different dishes the meal may have; `max_servings_per_dish`; and `nutrients`, limits on the meal's totals, each a `min` (the total must be at least this), a `max` (at most this) or both. A message says the same things in words.

## Step 1: the dishes allowed

A dish is allowed only if:

- its `meals` include the meal asked for, and
- none of its ingredients carries a tag that one of the diets excludes. This counts every ingredient the dish contains: those listed in the dish itself and those inside every component it uses, at any depth.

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

## Step 2: one serving of each dish

For each allowed dish, work out what one serving holds: each nutrient and the cost.

- An ingredient used in an amount `a` gives `a / per` times its row's values. For example 150 g of an ingredient listed per 100 g gives 1.5 times its values.
- One serving of a component holds its whole batch divided by its `makes`. A recipe using `a` servings of it gets `a` times that.
- A dish's serving is the sum over its ingredients.

## Step 3: the meals that qualify

A meal is a choice of between 1 and `max_dishes` different allowed dishes, each served a whole number of servings from 1 to `max_servings_per_dish`. Its totals are, for each nutrient and for cost, the sum over its dishes of servings times one serving's value.

The meal qualifies when every limit in the goals holds: each total is at least its `min` and at most its `max`. A total exactly equal to a limit meets it. Work exactly, without rounding; if you use floating-point numbers, treat a total within 0.000001 of a limit as equal to it.

## Step 4: the best meal

Among the meals that qualify:

1. **The highest score.** A meal's score is the sum of the `rating` of each dish it serves. A dish counts its rating once, however many servings of it are served.
2. **Then the lowest total cost.**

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
