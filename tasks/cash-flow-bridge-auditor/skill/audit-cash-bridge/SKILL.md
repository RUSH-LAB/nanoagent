---
name: audit-cash-bridge
description: Audit a draft annual cash bridge against the company's cash flow statement and report each wrong figure, the closing cash and the residual.
---

# Audit a cash bridge

A cash bridge walks from opening cash to closing cash in six figures, in this order: opening cash, operating, investing, financing, FX effect and closing cash, so that closing cash = opening cash + operating + investing + financing + FX effect. The person gives a draft bridge, in USD millions, and the company's cash flow statement for the year.

## Reading the statement

The statement is an accounting export: a CSV with a few title lines, then one row per line item and one column per year. Use the column for the bridge's year only.

- Amounts are in the unit the title lines state (often thousands of US dollars); convert them to millions to compare with the draft.
- Brackets mean a negative amount, `(1,200)` is -1,200, and `-` means zero. Commas separate thousands.
- Every statement words its lines its own way. The six figures are:
  - opening cash: the cash and cash equivalents at the beginning of the year (also "of the period" or "at January 1");
  - operating, investing and financing: each section's total, the net cash line that closes the section ("Net cash from operating activities", "Net cash provided by investing activities", "Net cash outflow from financing activities" and so on), never a subtotal inside the section such as "Cash generated from operations" or "Operating cash flows before movements in working capital";
  - FX effect: the effect of exchange rate changes on cash and cash equivalents (also "Net foreign exchange difference"), which sits after the net change in cash, not a foreign exchange adjustment inside operating activities; when the statement has no such line, the FX effect is 0;
  - closing cash: the cash and cash equivalents at the end of the year (also "of the period" or "at December 31").

## Comparing

A draft figure is wrong only when it differs from the statement's figure as a number: `45.0` and `45` are the same. Check all six figures, even when the draft balances. A draft whose figures add up can still be wrong.

The corrected closing cash is always the statement's closing cash.

The residual is the draft's closing cash minus the sum of the draft's other five figures, in exact decimal arithmetic. Write it in plain notation with as many decimal places as the most precise of the six draft figures (none when all are whole numbers), with a leading `-` when negative. A draft that balances has residual `0`, or `0.0` and so on when a draft figure has decimals.

## Output format

End your reply with `<answer>`, then the lines below, then `</answer>`, each on a line of its own.

First one line per wrong figure, in bridge order, of the form `Operating: draft 45, statement 50`. The figure's name is one of `Opening cash`, `Operating`, `Investing`, `Financing`, `FX effect` and `Closing cash`; the draft value is written exactly as the person wrote it; the statement value is in millions, in plain notation with a leading `-` when negative and no trailing zeros after a decimal point (`-20`, `5.5`, `0`). With no wrong figures there are no such lines.

Then `Corrected closing cash: ` and the statement's closing cash in millions, written the same way, then `Residual: ` and the residual.
