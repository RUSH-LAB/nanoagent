---
name: estimate-federal-tax
description: Estimate someone's 2025 federal income tax and refund or balance due from their wages, investment income, deductions, children and withholding.
---

# Estimate a 2025 federal tax refund

People ask before they file: "will I get money back?" Work out their 2025 federal income tax from what they tell you and compare it with what was withheld from their pay.

This estimate covers filing **single**, **married filing jointly** and **head of household**, with income from wages, bank interest, dividends and capital gains, and a credit for children under 17. If the person files separately, is 65 or older or blind, has business, rental or retirement income, claims the 2025 deductions for tips, overtime or car loan interest, or has an adjusted gross income above $200,000 ($250,000 married filing jointly), say this estimate doesn't cover their situation instead of answering. If their filing status, wages or federal withholding is missing, ask for it. Anything else they don't mention is zero.

Work in whole cents and compute in code, not by hand. Round each tax amount (each bracket's tax, the capital gains tax, each 15% piece) to the nearest cent, halves rounded up. Compute from the brackets exactly; never use the IRS tax table.

## Income

**Adjusted gross income** = wages + taxable interest + ordinary dividends + net capital gain or loss.

- Qualified dividends are part of ordinary dividends: never add them twice.
- Net capital gain or loss = short-term gains or losses + long-term gains or losses. A net loss counts only down to −$3,000; the rest carries to next year and doesn't enter 2025.

## Deduction

Take the larger of the standard deduction and the itemized deductions; if they are equal, take the standard.

| Filing status | Standard deduction |
|---|---|
| Single | $15,750 |
| Married filing jointly | $31,500 |
| Head of household | $23,625 |

Itemized deductions = mortgage interest + charitable gifts + state and local taxes (income or sales tax plus property tax), with state and local taxes capped at $40,000.

**Taxable income** = adjusted gross income − deduction, never below zero.

## Tax

Split taxable income into the **preferential part** = qualified dividends + the long-term gain that survives short-term losses (long-term gains + short-term result if the short-term result is a loss, otherwise long-term gains; zero if that is negative), but never more than taxable income, and the **ordinary part**, the rest.

The ordinary part is taxed by these brackets (each rate applies to the income between its threshold and the next):

| Rate | Single | Married filing jointly | Head of household |
|---|---|---|---|
| 10% | $0 | $0 | $0 |
| 12% | $11,925 | $23,850 | $17,000 |
| 22% | $48,475 | $96,950 | $64,850 |
| 24% | $103,350 | $206,700 | $103,350 |
| 32% | $197,300 | $394,600 | $197,300 |

The preferential part sits on top of the ordinary part in taxable income: the slice of it below the 0% limit is taxed at 0% and the rest at 15%. The 0% limit is $48,350 single, $96,700 married filing jointly and $64,750 head of household.

**Tax before credits** = ordinary tax + 15% tax.

## Child tax credit

Each child under 17 at the end of 2025 is worth $2,200. The credit first reduces tax before credits, down to no lower than zero. What's left of it can come back as the refundable part: the smallest of what's left, $1,700 per child, and 15% of wages above $2,500 (zero if wages are $2,500 or less).

**Total tax** = tax before credits − the credit used against it.

**Refund** = withholding + refundable part − total tax. If that is negative, they owe that amount instead.

## Output format

Explain briefly, then end the reply with `<answer>`, these lines, and `</answer>`, each on a line of its own. Amounts are dollars with a comma between thousands and two decimals, such as `$1,234.50`.

```
<answer>
Adjusted gross income: $X
Deduction: $X standard
Taxable income: $X
Tax before credits: $X
Child tax credit used: $X
Refundable child credit: $X
Total tax: $X
Refund: $X
</answer>
```

- `Deduction` ends with `standard` or `itemized`, whichever was taken.
- The last line is `Refund: $X`, or `Amount owed: $X` when they owe; a result of exactly zero is `Refund: $0.00`.
- With no children, both child credit lines are `$0.00`.
