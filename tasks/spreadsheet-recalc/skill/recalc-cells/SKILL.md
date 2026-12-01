---
name: recalc-cells
description: Computes spreadsheet cell values for formulas, errors, and circular references. Use it when asked to evaluate target cells.
---

# Recalc cells

## Job

Work out each requested cell’s exact value under the rules below, then write the submission file described under “Output file”. You may use a shell or Python; keep arithmetic exact rather than using binary floating point.

## Cell contents

- A cell starting with `=` is a formula; evaluate what follows the equals sign.
- A leading apostrophe marks text; the apostrophe is not part of the value.
- The bare words `TRUE` and `FALSE` are booleans.
- A decimal literal is a number.
- Anything else is text.
- A cell not listed is empty.
- If a formula’s result is an empty cell, report the numeric value zero; only an unlisted cell is empty.

## Operators and evaluation order

Unary `+` and `-` bind tighter than `^`, so the sign is applied before exponentiation. Then precedence, highest to lowest, is:

- `^`
- `*` and `/`
- `+` and `-`
- comparisons: `=`, `<>`, `<`, `<=`, `>`, `>=`

All binary operators group left to right.

For arithmetic, each operand is coerced:

- empty becomes numeric zero
- boolean true becomes numeric one, false becomes numeric zero
- any text, including text that looks numeric, causes an invalid-value error

Division by zero gives a division-by-zero error. For exponentiation, the exponent must be a whole number, otherwise an invalid-number error; zero raised to zero is an invalid-number error; zero raised to a negative whole-number exponent is a division-by-zero error.

Comparisons return a boolean. Numbers compare numerically. Text compares case-insensitively. Boolean false is less than boolean true. Across kinds, number is less than text, and text is less than boolean. An empty operand is treated as numeric zero, empty text, or boolean false to match the other side; two empty operands are equal.

## Errors

Operands and arguments are evaluated left to right, coercing each as it is evaluated. The first error met is the result. The only exceptions are the branch of `IF` that is not taken and the alternative supplied to `IFERROR`.

The possible error conditions are division by zero, invalid coercion or argument type, unknown name or function, invalid numeric operation, and circular reference. Report an error by its code, exactly as written: `#DIV/0!` for division by zero, `#VALUE!` for an invalid coercion or argument type, `#NAME?` for an unknown name or function, `#NUM!` for an invalid numeric operation, and `#CIRC!` for a circular reference.

## Functions

Only the functions below are recognized. Any other function name, or any bare name that is not `TRUE`, `FALSE`, or a cell reference, gives an unknown-name error. A wrong number of arguments gives an invalid-value error, checked before any argument is evaluated.

- `SUM`, `AVERAGE`, `MIN`, `MAX`, `COUNT`: accept one or more arguments. A range or cell-reference argument contributes only the numbers in its cells, taken by row then column; text, booleans, and empty cells there are skipped, and an error there becomes the result. Any other argument is coerced like an operand and counts. `AVERAGE` with no numbers gives a division-by-zero error. `MIN` and `MAX` with no numbers give the numeric value zero. `COUNT` returns the count of numbers.
- `ROUND(x, digits)`: rounds half away from zero. `digits` is truncated toward zero to a whole number and may be negative.
- `ABS(x)`.
- `AND`, `OR`, `NOT`: each argument is coerced to boolean; a number is true unless it is zero, empty is false, text is an invalid-value error. Every argument is evaluated.
- `IF(cond, then, else?)`: `cond` is coerced to boolean. Only the chosen branch is evaluated. With no `else`, a false condition gives boolean false.
- `IFERROR(value, alternative)`: returns `alternative` when `value` is an error, otherwise returns `value`.

A range used anywhere except as an argument of `SUM`, `AVERAGE`, `MIN`, `MAX`, or `COUNT` gives an invalid-value error.

## Circular references

Before evaluating, decide circularity statically. Draw an arrow from every formula cell to every cell its formula mentions, expanding ranges and including both `IF` branches and both `IFERROR` arguments. Any cell that can follow arrows back to itself, including a direct self-reference, is a circular-reference error, even if the arrow is in a branch not taken. Other cells evaluate normally; mentioning a circular-reference cell gives that same error, which `IFERROR` can catch.

## Numeric reporting

Report numeric values with at least eight significant figures. A reported number is accepted within one millionth times the larger of one and the absolute exact value.

## Output file

Write a submission file beside `answer.json`. Form its path as:

`values/<workbook>-<first ten hex digits of the SHA-256 of the target addresses in the given order, joined by commas>.json`

Use the workbook name exactly as given, target addresses exactly as given, commas with no spaces, and lowercase hex digits.

The file is a single JSON object identical to `answer.json`: exactly the keys `workbook`, `targets`, `values` and `path`, where `path` is the file's own path. `values` has one object per target, in the order of the targets, each with exactly the keys `cell`, `kind`, `number` and `text`. The `number` value is the number for a numeric kind, otherwise zero. The `text` value is the exact text for text, the exact boolean text for booleans, the exact error code text for errors, or an empty string for empty and numeric values.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "workbook": "<the task's workbook>",
  "targets": [
    "<string>"
  ],
  "values": [
    {
      "cell": "<the target's address, as in targets>",
      "kind": "<one of number, text, boolean, empty, error>",
      "number": <a number: the number when kind is number (at least 8 significant figures); 0 for every other kind>,
      "text": "<string>"
    }
  ],
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>"
}
```

Its fields:

- `workbook` (text): The task's workbook
- `targets` (list): The task's targets, in its order
- `values` (list): One value per target, in the order of targets
  - `cell` (text): The target's address, as in targets
  - `kind` (one of `number`, `text`, `boolean`, `empty`, `error`): The value's kind
  - `number` (number): The number when kind is number (at least 8 significant figures); 0 for every other kind
  - `text` (text)
- `path` (text): The saved file, values/<workbook>-<first 10 hex digits of sha256 of the targets joined by ','>.json
