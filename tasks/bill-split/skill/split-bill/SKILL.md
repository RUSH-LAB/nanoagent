---
name: split-bill
description: Split a group restaurant bill to the cent, with shared dishes, a coupon, food and alcohol tax, a tip and maybe one treated guest.
---

# Split a bill

Work everything out in exact fractions (a shell or Python with `fractions` is fine). Round only at the very end, as described under "Rounding".

## Steps

1. **Line cost.** Each line costs price × quantity. It is shared equally by only the people who had it.
2. **Coupon** (at most one).
   - A percent coupon takes that percent off each item it names.
   - A dollar coupon takes that amount off the items it names together, but never more than those items cost together, spread over them in proportion to their cost.
   - Items the coupon does not name get nothing off.
3. **Tax.** Each line is taxed at its kind's rate (food or alcohol) on its cost after the coupon.
4. **Tip.** The tip is the tip percent of each line's cost before the coupon and before tax.
5. **Each person** owes, for every line they shared: (cost after coupon + its tax + its tip) ÷ the number of people sharing it. Everyone at the table is included, even someone who had nothing.
6. **Treat.** If the group treats someone, that person owes 0.00, and what they would have owed is split equally among everyone else at the table, including anyone who had nothing.

## Rounding

- The total is the exact sum of everyone's amounts, rounded to the nearest cent, halves up.
- Cut each person's exact amount down to the cent.
- The cents still missing from the total go one each to the people with the largest cut-off remainders; on a tie, the name first in A to Z order gets its cent first.

The shares then add up to the total exactly.

## Output format

End the reply with the answer between `<answer>` and `</answer>`, on lines of their own: one line per person at the table, in A to Z order, then the total, each as the name, a colon and dollars with two decimals, and nothing else inside:

```
<answer>
Name: $12.34
Other name: $0.00
Total: $12.34
</answer>
```

Write each name exactly as the request gives it, and list people who owe nothing as $0.00.
