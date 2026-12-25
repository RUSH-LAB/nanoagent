# Specification: the simulated TurboTax app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-money`, `apps/turbotax/`.

## Connector: our own tools

Intuit's connector (ai-inc.turbotax.intuit.com) shows its tools' arguments only to an account. Its help page says it estimates a refund and suggests ways to file; it changes no return. No text of Intuit's is copied. No licensed connector found keeps a return:

| Candidate | Licence | Why not |
|---|---|---|
| filedcom/opentax | AGPL-3.0 | a command line, no connector |
| dma9527/irs-taxpayer-mcp | MIT | 45 calculators, no return kept |

So names, arguments and descriptions are ours (app.py says so), after MyPCBench's three SpeedTax errands.

## Tools (12)

Look: `list_tax_returns, get_tax_return, get_tax_summary` (the review step; files nothing), `tax_estimate`
Change the 2025 return: `update_personal_info, add_dependent, remove_dependent, add_income_form, update_income_form, delete_income_form, update_deductions, file_tax_return`

## Scope: a plain federal Form 1040 for 2025

- Income: W-2, 1099-INT, 1099-DIV, 1099-B, 1099-NEC with expenses, 1099-G unemployment.
- Deductions: student loan interest, half of self-employment tax, standard or itemized (medical, state and local taxes, mortgage interest, charity), business income, tips, overtime, car loan, seniors.
- Credits: child tax credit with its refundable part, other dependents, earned income credit.
- All five filing statuses.
- Refused by name: income above $200,000 (joint $250,000, separate $125,000), 1099-R, Social Security, 1099-K, 1099-MISC, K-1, rent, IRA, HSA, education, child care, energy, health insurance, Form 8615, goods given above $500, excess social security tax, state returns, extensions, amended returns.
- Older returns are shown as the data gives them.

## Rules and sources (irs.gov, read 25 December 2026)

| Rule | Source |
|---|---|
| Lines, rounding, standard deduction, Tax Table, gains worksheet, earned income credit, student loans, Schedule 1-A | Instructions for Form 1040 (2025) |
| Itemized deductions, gains, self-employment tax, child tax credit, business income | Schedules A, D, SE, 8812, Form 8995 (2025) |
| Loss of $3,000 at most; cash gifts up to 60% of income | Topic 409; Publication 526 |
| The numbers behind the credit table | Revenue Procedure 2024-40, section 2.06; every cell of the table was compared |
| The prior year's adjusted gross income signs a return | individuals/validating-your-electronically-filed-tax-return |

## Data a case supplies

```json
{"user": {"name": "Ann", "email": "..."}, "returns": [
 {"tax_year": 2024, "status": "filed", "filing_status": "single", "taxpayer": {"name": "Ann", "birth_date": "1980-05-05"}, "dependents": [], "deductions": {},
  "forms": [{"id": "w24", "form": "W-2", "payer": "...", "person": "taxpayer", "amounts": {"wages": 61000.5}}], "filed_on": "2025-03-01",
  "totals": {"adjusted_gross_income": 61001, "total_tax": 5400, "federal_refund": 812, "state_refund": -40}},
 {"tax_year": 2025, "status": "in_progress", "filing_status": "single", "taxpayer": {"name": "Ann", "birth_date": "1980-05-05"}, "dependents": [], "deductions": {"mortgage_interest": 9000},
  "forms": [{"id": "w1", "form": "W-2", "payer": "...", "person": "taxpayer", "amounts": {"wages": 75000.25, "federal_tax_withheld": 6200}}]}]}
```

A refund below zero was owed. No tool starts a return: a case that wants an empty one supplies it. No social security numbers are kept.

## Our choices

- Everybody has a valid social security number, nobody else claims the child, and what the user enters as deductible is so.
- A person who files separately, or can be claimed by another, gets no earned income credit; a separate return has no boxes for the spouse's age or blindness.
- Penalties and interest are pointed out, not worked out; a return filed after April 15, 2026 is called late.
- A dependent is `child`, `sibling_or_descendant`, `parent`, `other_relative` or `not_related`. The last needs 12 months with the user and never gives head of household (Instructions for Form 1040, Who Qualifies as Your Dependent, Step 4; Head of Household, Test 2).
- Tips plus overtime above wages and freelance profit are refused, and so is income tax withheld above the form's income.
- A W-2 without box 3 needs attention only when wages and freelance profit together pass $176,100.
- The taxpayer's birth_date must be the same on every return.
- Filing needs the 2024 return's adjusted gross income (0 without one) and nothing left under needs_attention; it is final.
