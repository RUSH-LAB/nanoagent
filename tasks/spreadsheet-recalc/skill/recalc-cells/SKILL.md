---
name: recalc-cells
description: Work out the values of spreadsheet cells (formulas, errors, circular references) under exact, stated evaluation rules.
---

# Recalculate spreadsheet cells

Work out the value of each cell asked for. Keep arithmetic exact (fractions, not binary floating point): 1/3 stays 1/3 until you print it.

## Reading the sheet

- The cells may be listed by address (`B5 =SUM(B1:B4)`) or come as a CSV of the grid: row n of the file is sheet row n, the first column is A, the next B, and so on; an empty field is an empty cell.
- A content starting with `=` is a formula. A leading apostrophe marks text (`'12` is the text 12, not a number). `TRUE` and `FALSE` are booleans. A decimal (`12`, `-3.5`, `0.125`) is a number. Anything else is text.
- A cell not given is empty. A formula's value is its result, except that a result which is an empty cell gives the number 0: only a cell with no content is empty.

## Operators

Highest precedence first:

1. unary `-` and `+` (tighter than `^`: `-2^2` is 4)
2. `^`
3. `*` and `/`
4. `+` and `-`
5. comparisons `=` `<>` `<` `<=` `>` `>=`

Every binary operator groups left to right: `2^3^2` is 64, `10-4-3` is 3, `1<2<3` is `(1<2)<3`.

Arithmetic operators, unary ones too, coerce each operand: empty is 0, TRUE is 1, FALSE is 0, and any text (even `'12`) is `#VALUE!`. `x/0` is `#DIV/0!`. For `x^y`, y must be a whole number, else `#NUM!` (`2^0.5` is `#NUM!`); `0^0` is `#NUM!`; 0 to a negative power is `#DIV/0!`.

Comparisons give TRUE or FALSE: numbers by value; texts ignoring case (`"b" > "Apple"`); FALSE < TRUE; across kinds, every number < every text < every boolean. An empty operand counts as 0, "" or FALSE to match the other side; two empties are equal.

## Errors

Operands and arguments are evaluated left to right, each coerced as it is evaluated; the first error met (an error value, or a coercion that fails) is the result. Only an IF branch not taken and IFERROR escape this. The codes are `#DIV/0!`, `#VALUE!`, `#NAME?`, `#NUM!` and `#CIRC!`.

## Functions

Any other function, and any bare name that is not TRUE, FALSE or a cell address, gives `#NAME?`. A wrong number of arguments gives `#VALUE!`, checked before any argument is evaluated.

- `SUM`, `AVERAGE`, `MIN`, `MAX`, `COUNT` (one or more arguments): an argument that is a range (`A1:C3`) or a single cell reference (`B4`) counts only the numbers in its cells, by row then column; text, booleans and empty cells there are skipped, and an error there is the result. Any other argument (a literal or an expression) is coerced like an operand and counts. AVERAGE with no numbers is `#DIV/0!`; MIN and MAX with no numbers give 0; COUNT counts the numbers.
- `ROUND(x, digits)`: half away from zero; digits is truncated toward zero to a whole number and may be negative. `ROUND(-2.5,0)` is -3, `ROUND(7.245,2)` is 7.25 (numbers are exact decimals, so that is a true half), `ROUND(1234.5,-2)` is 1200.
- `ABS(x)`.
- `AND(...)`, `OR(...)` (one or more arguments), `NOT(x)`: each argument becomes a boolean (a number is TRUE unless 0, empty is FALSE, text is `#VALUE!`); every argument is evaluated.
- `IF(cond, then[, else])`: cond becomes a boolean as for AND; only the chosen branch is evaluated; with no else, a false cond gives FALSE.
- `IFERROR(value, alternative)`: the alternative if value is an error, else value.

A range anywhere but as an argument of SUM, AVERAGE, MIN, MAX or COUNT is `#VALUE!`.

## Circular references

Decide these before evaluating anything. Draw an arrow from each formula cell to every cell its formula mentions (ranges expanded, both IF branches, both IFERROR arguments). Every cell that can follow arrows back to itself, a self-reference included, is `#CIRC!`, even when the arrow sits in an IF branch that would not be taken. Other cells evaluate normally: mentioning a `#CIRC!` cell yields `#CIRC!` like any error, which IFERROR catches.

## Reply

End the reply with one line per requested cell, in the order asked:

```
<cell>: <value>
```

A number in plain decimal digits with at least 8 significant figures when it does not terminate (`830.09333333`); text exactly, without quotes; a boolean as `TRUE` or `FALSE`; an error as its code (`#DIV/0!`).
