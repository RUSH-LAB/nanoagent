---
name: solve-system
description: Work out unknown amounts from facts that each add them up, such as prices from receipt totals, exactly, or show the facts allow no answer or many.
---

# Solve for unknowns from linear facts

Many questions come down to a few unknown numbers and as many facts, each saying that some multiples of the
unknowns add up to a known total: prices from receipts that show only the total, ticket counts from takings,
homework equations. Find the unknowns exactly, or show that the facts cannot give one answer.

## The steps

1. Name the unknowns, in the order the request first mentions them.
2. Write each fact as one equation: so many of each unknown add up to a total. "Three times as many pears as plums"
   is pears minus 3 times plums equals 0; "5 more apples than pears" is apples minus pears equals 5.
   Keep every number exactly as given, money in the unit the request uses (dollars stay dollars).
3. Reduce the equations by exact elimination, with whole numbers and fractions only, never rounded decimals.
4. Decide which of three cases it is:
   - **one**: the facts fix every unknown to a single value.
   - **none**: the facts contradict each other, so no values satisfy all of them. Do not drop a fact, average,
     or guess which one is wrong; the answer is that there is none.
   - **many**: the facts agree but do not pin the unknowns down, because some fact follows from the others. Do not
     pick one of the possible answers or assume a value; the answer is that there are many.
5. Check a solution by putting it back into every fact.

## Output format

End your reply with `<answer>` on a line of its own, then the lines below, then `</answer>` on a line of its own.

When the facts fix one solution: `Solutions: one`, then one `name: value` line per unknown, in the order the
request first mentions them. Write each value exactly, with no unit or currency sign: a whole number when it is
whole (`12`), a decimal when it ends (`4.25`, `-0.5`), and otherwise a fraction in lowest terms (`-7/3`), never a
rounded decimal. For a pen and a pad, that might be:

```
<answer>
Solutions: one
pen: 1.5
pad: 7/3
</answer>
```

When the facts contradict each other, the only line is `Solutions: none`. When they agree but allow many
solutions, the only line is `Solutions: many`.
