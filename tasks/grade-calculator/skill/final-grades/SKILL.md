---
name: final-grades
description: Work out every student's final percentage and letter grade from a course syllabus and gradebook, and save them as grades.csv.
---

# Final grades

The syllabus gives the categories with their weights (they add up to 100) and how many lowest items each drops, the late penalty (percentage points per day late, and its maximum) and the cutoffs for A, B, C and D. The gradebook lists every student's items: points earned, points possible and days late.

## Rules

Work in exact fractions until a step says to cut or round.

1. **Item percentage.** 100 × earned ÷ possible. An item with no score (earned missing or null) counts as 0.
2. **Late penalty.** A late item loses the per-day points for each day late, but never more than the maximum, and never below 0%. The penalty is in percentage points, not a share of the score.
3. **Drop lowest.** In each category, drop that many of the lowest item percentages (after penalties), but always keep at least one item. Among equal percentages, drop the item whose name comes first in A to Z order.
4. **Category percentage.** The mean of the items kept, cut toward zero to 6 decimals (82.6666669 becomes 82.666666).
5. **Final percentage.** Add category percentage × weight over every category (using the 6-decimal values), divide by 100, then round to 2 decimals, halves up: 89.995 becomes 90.00.
6. **Letter.** Compare the rounded percentage with the syllabus's own cutoffs (often not 90/80/70/60): the highest letter whose cutoff it reaches, reaching it exactly included. Below the D cutoff is F.
7. **Incomplete.** A student with no item at all in some category gets no percentage and no letter: they are incomplete.

## The result

Save `grades.csv` in the working folder, with the header `student,percent,letter` and one row per student in the gradebook's order: the name as the gradebook writes it, the percentage with exactly two decimals (`90.00`), and the letter. An incomplete student's row has an empty percent and the letter `INC`:

```
student,percent,letter
Name,90.00,A
Other,,INC
```
