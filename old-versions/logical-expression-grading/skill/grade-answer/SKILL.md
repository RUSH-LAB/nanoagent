---
name: grade-answer
description: Grades a student's boolean expression against a truth table, and proposes the minimal correction if it fails. Use when asked to evaluate a boolean expression and fix it.
---

# Grade answer

## Task Overview
You are given a single student‑selected expression for one exam question. You must grade it against the expected truth‑table outputs, and if it fails, propose the minimal correction using allowed structural edits. The data you need appears in your message: the variable order and their meanings, the expected outputs for all rows (in a fixed order), and the student’s exact expression.

## Input Conventions
- Variable names are uppercase letters, as given.
- Operators: `NOT`, `AND`, `XOR`, `OR`. Precedence (high to low): `NOT`, `AND`, `XOR`, `OR`. Binary operators are left‑associative.
- Truth‑table rows are listed in a specific order: first the variables are listed in their given order; the first variable is `false` for the first half of rows, then `true` for the second half, and the last variable flips fastest (`false, true, false, true, ...`) within each block. You must compare the student’s expression output to the expected outputs in that exact row order.
- Whitespace and redundant parentheses are always free (they do not count as edits and do not affect parsing).
- Swapping the operands of a binary operator is **not** a free edit; it costs at least one edit.

## Grading Procedure
1. **Parse** the student’s expression. If it cannot be parsed, mark it as a parse failure (see below).
2. If it parses, **evaluate** it on every truth‑table row. Compare each output with the expected value for that row, in the order given.
3. If **all** rows match, the student **passes**: report the grade as pass, no counterexample, no correction, no edit steps.
4. If **any** row does not match, the student **fails**. You must:
   - Pick a mismatching row (any row where the expected output is not equal to the actual output; the first one in the given order is a good choice). Record the full assignment of all variables (each `true`/`false`) and the actual vs expected boolean for that row.
   - Find the **minimal** correction: the fewest number of allowed single edits that makes the expression return the expected output on **every** row. Try one edit first, then two, etc., until a correct expression is found.

## Allowed Single Edits
Each edit changes a single place in the expression tree. The possible edits are:
- **Replace** one variable with another **allowed** variable (from the given set).
- **Replace** one binary operator with `AND`, `OR`, or `XOR`.
- **Add** or **remove** a `NOT` (on a subexpression).
- **Add** or **remove** a binary operator together with a single variable as its left **or** right operand. (Example: changing `A` to `A AND B` or to `B AND A` – both cost one edit.)
- **Rotate** three adjacent operands with a single rotation, keeping the operand and operator order. (Example: `(B AND S) OR E` becomes `B AND (S OR E)` in one edit. The rotation must preserve the left‑to‑right order of operands and operators.)

Use explicit parentheses whenever the edit changes the grouping or precedence structure. Whitespace and redundant parentheses are free.

## Correction Search
- Start with edit distance 1. For every possible single edit (according to the list above), apply it, evaluate the new expression on all rows, and check if it matches. If yes, that is the minimal correction.
- If no single edit works, try all pairs of edits (one after another), then triplets, etc., until a correct expression is found. You must ensure that each intermediate step is parseable.
- The final corrected expression must be parseable and must match all expected outputs.

## Handling Unparseable Expressions
- If the student’s original expression cannot be parsed, the grade is **fail**.
- You must report the exact parse error message as given (do not invent your own).
- You must also provide a correct model expression that satisfies the truth table (you can construct one yourself, verified against all rows). Mark it as the corrected expression.
- No counterexample is needed (the expression never produced an output), and `edit_steps` is empty.

## Output Requirements
After you have determined the grade and any correction, you must produce the following pieces of information (the exact structure will be described to you separately):

- The **question ID** and **student ID** exactly as provided in the message.
- The **original expression** exactly as written by the student.
- Whether the student **passed** (true/false).
- A **counterexample** if the student failed with a parseable expression: the full assignment of all variables for a mismatching row, plus the actual and expected booleans for that row. Otherwise `null`.
- A **parse error** if the expression was unparseable; otherwise `null`.
- A **corrected expression** (if the original failed) or `null` if it passed.
- A list of **edit steps**: the full expression after each single edit, starting from the original (or the first edit applied), and ending with the corrected expression. Each element is a complete, parseable expression. If the original passed or was unparseable, this list must be empty.
- A brief **explanation** of the grade and, when applicable, how the correction fixes the mismatches.

Remember: you are the agent that does the computation; you have access to a shell and Python. Use them to parse and evaluate the expressions, simulate the truth table, and search for edits as needed. The data you are given is self‑contained; no external source is needed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "question_id": "<the question ID exactly as given>",
  "student_id": "<the student ID exactly as given>",
  "original_expression": "<string>",
  "passed": <true or false: boolean>,
  "counterexample": {
    "assignment": {
      "<key>": <true or false: boolean>
    },
    "actual": <true or false: boolean>,
    "expected": <true or false: boolean>
  },
  "parse_error": <text or null: string>,
  "corrected_expression": <text or null: string>,
  "edit_steps": [
    "<string>"
  ],
  "explanation": "<explain the grade and, when applicable, how the correction fixes the error>"
}
```

Its fields:

- `question_id` (text): the question ID exactly as given
- `student_id` (text): the student ID exactly as given
- `original_expression` (text)
- `passed` (true or false)
- `counterexample` (object or null)
  - `assignment` (object)
    - each key maps to a true or false
  - `actual` (true or false)
  - `expected` (true or false)
- `parse_error` (text or null)
- `corrected_expression` (text or null)
- `edit_steps` (list): Expression after each single edit, ending at the corrected expression
- `explanation` (text): Explain the grade and, when applicable, how the correction fixes the error
