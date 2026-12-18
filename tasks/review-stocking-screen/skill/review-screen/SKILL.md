---
name: review-screen
description: Run candidate products through the store's review screen, using the review aggregator, and say which one to stock.
---

# The review screen

When we're choosing which of a few candidate products to stock, we run them through our review screen: a fixed set of rules for which customer reviews count and how each product is scored. The reviews come from our review aggregator, which pulls them from the retailers that sell each product. You read every review of every candidate, apply the screen, and say which product to stock.

## The review aggregator

The aggregator is the program `tools/reviews.py` in this skill's folder (the folder this SKILL.md is in). Run it with `python` from your workspace, the folder that holds the aggregator's data (`.reviews`):

- `python <skill folder>/tools/reviews.py products` lists the candidate products: product id, name and brand.
- `python <skill folder>/tools/reviews.py product <id>` shows a product's variants (colours or sizes), its current model year and the retailers that carry it.
- `python <skill folder>/tools/reviews.py reviews <id> [--variant <name>] [--retailer <name>] [--page <n>]` shows one page of up to 10 review cards of the product, newest first, with "Page N of M". Without `--variant` it shows the product's first variant; without `--retailer`, every retailer; without `--page`, page 1. Put a name with spaces in quotes.

The variants of a product share one pool of reviews, so each variant's pages show the same reviews (the same review ids), plus any reviews of that variant only.

Every page starts with the listing's rating summary (average, count and a five-row histogram), then the cards. Each card shows:

- the review id, the reviewer's name and reviewer id, the star rating and the date it was posted;
- a badges line, when it has badges: `Verified purchase`, and an incentive label where there is one (`Received free product`, `Product Tester Program`, `Brand Ambassador`, `Discounted in exchange for review` or `Early Reviewer Rewards`);
- `Model: <year> | Variant: <name> | Sold by <retailer>`;
- `Originally posted on <retailer> as review <id>`, on a syndicated copy: a review one retailer copied from another, under its own review id;
- `Edited <date>`, on an edited review, whose card shows its current title, text and rating;
- the review's title, in quotes, and its text;
- the seller's response, if any;
- `Helpful (N) | Report`.

Never open, read, copy or edit anything in `.reviews` yourself: it is the aggregator's own data.

## Which reviews count

For each product:

1. Collect every review of the product, across all its variants, all its retailers and all pages.
2. A review id seen more than once (on several variants or pages) is one review.
3. A syndicated copy counts as its original, once. Where versions of the same review differ (an original and its copies), use the one with the latest date: an edited review's date is its edit date.
4. Reviews posted by different reviewer ids with exactly the same title and text (character for character, ignoring only leading and trailing spaces) are spam, and every one of them is left out, the first included. Reviews that differ in any character are not spam.
5. Leave out reviews without `Verified purchase`, reviews with an incentive label, and reviews of a model year other than the product's current model year.

The reviews left are the ones that count.

## Scores

Over the reviews that count:

- **Counted**: how many there are.
- **Smoothed rating**: (20 × 4.0 + the sum of their stars) / (20 + counted), rounded to 2 decimals, half up.
- **Defect rate**: the share of counted reviews that have 2 stars or fewer and whose title or text contains a phrase from our QA list, as a percentage rounded to 1 decimal, half up (0.0% when none count). A phrase is matched case-insensitively as a whole word or words: no letter or digit may come directly before or after it, so `leak` is not found in `leakage` and `broke` is not found in `broken`, which is on the list in its own right. The QA list: `stopped working`, `quit working`, `won't turn on`, `dead on arrival`, `broke`, `broken`, `cracked`, `burning smell`, `smoke`, `smoking`, `leak`, `leaks`, `leaked`, `leaking`, `overheat`, `overheats`, `overheated`, `overheating`, `melted`, `sparked`, `sparks`, `rust`, `rusted`.

## Decision

A product qualifies if it has at least 20 counted reviews and a defect rate of at most 10.0%. Stock the qualifying product with the highest smoothed rating; on a tie, the one with more counted reviews; then the lower product id. If no product qualifies, stock none.

## Output format

Explain your findings as you like, then end your reply with `<answer>` on a line of its own, then one line per candidate product, in any order:

```
<product id>: counted <n>, rating <x.xx>, defect <y.y>%
```

then `Stock: <product id>`, or `Stock: none` if no product qualifies, then `</answer>` on a line of its own. For example:

```
<answer>
P-10001: counted 24, rating 4.12, defect 4.2%
P-10002: counted 31, rating 4.05, defect 0.0%
Stock: P-10001
</answer>
```
