---
name: project-retirement
description: Find the earliest age someone can retire under the 4% rule by projecting their savings year by year from their age, savings, take-home pay and spending.
---

# Projecting retirement with the 4% rule

You need the person's current age, invested balance, annual take-home income (after tax; never estimate it from a gross salary) and annual spending. If any is missing, ask. Rates the person doesn't give take these defaults: **investment return 9%, wage growth 2%, spending inflation 2%** a year.

## The projection

Work in whole cents and simulate in code, not by hand. Check every birthday from the current age through 100.

1. **Check.** At each birthday, retirement is possible when investments are at least 25 times that birthday's annual spending (a 4% withdrawal). If the current age already qualifies, the answer is now.
2. **Otherwise work one more year.** Return = investments × return rate, rounded to the nearest cent, half a cent rounding up. Next birthday's investments = investments + return + this year's income − this year's spending. New savings start earning only the following year.
3. **Then grow income and spending** for the next year by wage growth and inflation, each growth amount rounded the same way.
4. **Savings run out** if investments would go negative: stop at that next birthday with investments at 0.
5. **Not by 100** if age 100 is checked without qualifying.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own:

```
<answer>
Retire at: 58
Reason: goal reached
Final age: 58
Investments: 2604411.37
Required: 2575000.00
</answer>
```

- `Retire at`: the earliest qualifying age, or `never`.
- `Reason`: `goal reached`, `savings run out` or `not by 100`.
- `Final age`: the birthday the projection ends at (the qualifying one, the one where savings ran out, or 100).
- `Investments` and `Required`: the investments at the final age (0 when savings ran out) and 25 times that age's annual spending, in dollars with two decimals and no thousands separators.
