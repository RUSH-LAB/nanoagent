---
name: solve-system
description: Solves a square linear system exactly over the rationals, classifying it as unique, none, or infinitely many. Use when asked to solve Ax = b exactly.
---

# Solve system

## Job

You are given a square system of linear equations: a coefficient matrix and a right-hand side vector. The number of equations equals the number of unknowns, and the unknowns are given in a fixed order. Determine whether the system has exactly one solution, no solution, or infinitely many solutions. If solutions exist, produce one exact solution list.

## Computation rules

- Treat every given number as an exact rational number, even if written as an integer.
- Use exact arithmetic only. Never use decimals, floating-point values, or rounded approximations.
- Use exact row reduction on the coefficient matrix and on the augmented matrix to compare their ranks.
- If the two ranks are equal and equal to the number of unknowns, the system has a unique solution.
- If the augmented matrix has larger rank than the coefficient matrix, the system has no solution.
- If the two ranks are equal but smaller than the number of unknowns, the system has infinitely many solutions.
- Classify the result as `unique`, `none`, or `infinite`.
- For infinitely many solutions, choose convenient exact values for the free unknowns (for example, zero) and solve for the remaining unknowns. Any one exact solution is acceptable.
- For no solution, provide an empty solution list.

## Exactness conventions

- Write every value as an integer or a fraction in lowest terms.
- Write whole values as integers, not as fractions with denominator 1.
- Put a negative sign in the numerator of a fraction, for example `-7/3`.
- Do not write mixed numbers or decimals.
- The solution list must have one entry per unknown, in the same order the unknowns were presented.
- Never round, truncate, or approximate.

## Working independently

- The system data is in the message; do not look up or retrieve anything else.
- You may use a shell, Python, or any of your own tools to compute. Exact fractions are preferred over floating point.
- Check your result when convenient by substituting it back into the original equations or by re-checking the ranks.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of unique, none, infinite>",
  "solution": [
    "<an exact integer or fraction, as text>"
  ],
  "gave_up": <true or false: true only if you could not solve it>
}
```

Its fields:

- `status` (one of `unique`, `none`, `infinite`): Whether Ax = b has exactly one solution, none, or infinitely many
- `solution` (list): x1..xn in order, each as text: an integer such as `3` or a fraction in lowest terms such as `-7/3`; empty when status is none
- `gave_up` (true or false): True only if you could not solve it
