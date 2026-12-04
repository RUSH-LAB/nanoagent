---
name: audit-uc-expense-report
description: Audits a UC travel expense report against the G-28 handbook, listing under-reimbursed lines and the corrected total. Use when a report and trip data are given.
---

# Audit uc expense report

## Task overview

You are given a single University of California travel expense report and trip header. Audit every expense line against the toy G‑28 handbook. For each line, decide whether it is reimbursed in full, and if not, the reason. Then compute the correct total reimbursable amount.

All money amounts are integer US cents. Apply the rules exactly, in the order described.

## Policy rules (paraphrased from G‑28)

- **Paid once** – each true expense is reimbursed once.
- **Personal expenses** – not reimbursed.
- **Receipts** – airfare, lodging (itemized), and registration fees always require a receipt. Meals, incidentals, local transportation, and any miscellaneous expense require a receipt when they cost $75 or more (≥ 7500 cents). A gift to a host requires a receipt when it costs $25 or more (≥ 2500 cents).
- **Lodging** (CONUS, under 30 days) – actual cost up to $333.00 per night (33300 cents), before taxes and mandatory fees. A higher rate is allowed only if price comparisons were made at booking, or if the traveler attended a conference and stayed at the prearranged conference hotel.
- **Meals & Incidentals (M&IE) cap** (CONUS, under 30 days) – actual cost per day up to $92.00 (9200 cents). Only what was actually spent is paid; the cap is not a per‑diem.
- **Trips under 24 hours** – M&IE is not reimbursed unless the trip includes an overnight stay supported by a lodging receipt. If it does, the entire trip shares a single $92 daily cap, even if it spans two calendar days.
- **Airfare** – coach or discounted class is required. Business/first class may be reimbursed only if the claim documents one of four circumstances (only service, coach more expensive/time‑consuming, overnight travel prevents rest, or disability/medical need) or has prior Chancellor’s written authorisation. Otherwise only the coach fare is paid.
- **Long‑term trips** (30 days or more) – actual lodging and M&IE are capped at 100% of the combined federal per‑diem rate per day. Lodging taxes are reimbursed separately.
- **Host gift** – a gift to a host when lodging with a friend/relative is reimbursed up to $75.00 (7500 cents).

## Clarifications (toy rules)

Apply these exactly; they are the authoritative interpretation.

### C1. Check order  
For each line, examine in this order and stop at the first failure:  
1. duplicate  
2. personal  
3. missing receipt  
4. its category rule (lodging, airfare, host gift, or M&IE cap).  

A line failing check 1, 2, or 3 pays 0. Such a line never counts toward an M&IE cap and never supports an overnight stay.

### C2. Duplicate  
A line is a duplicate when an earlier line (with a lower line identifier) has the same receipt identifier, category, date, and amount. The earlier line stands; the later line pays 0 (reason `duplicate_line`). A line with no receipt is never a duplicate. Different receipt identifiers are different expenses, even at the same merchant and for the same amount.

### C3. Daily M&IE cap (24 hours up to 30 days)  
Lines with category `meal` or `incidental` are M&IE lines. Group them by calendar date. Each date may pay at most 9200 cents total. Pay lines in line‑identifier order: each line pays in full while the date’s used total remains under 9200; the line that would cross pays the remainder; later lines on that date pay 0. A line paid less than its amount is flagged `mie_over_cap`. No proration for first/last day; no carry‑over; the federal per‑diem rate is irrelevant here.

### C4. Under 24 hours  
“Less than 24 hours” means total trip minutes < 1440. Exactly 1440 is not less, so that trip follows C3. An overnight stay exists if at least one lodging line passes checks 1–3.  
- No overnight stay: every M&IE line pays 0 (reason `mie_short_trip_no_overnight`).  
- With an overnight stay: all M&IE lines share a single 9200‑cent cap, paid in line order exactly as in C3 (flags `mie_over_cap`).

### C5. 30 days or more  
Total trip minutes >= 43200 (30 × 1440) defines a long‑term trip. A trip of 43199 minutes is under 30 days.  

### C6. Lodging cap (standard trips, under 30 days)  
The cap applies per night to the nightly rate.  
- If nightly rate ≤ 33300, the line pays in full.  
- If nightly rate > 33300, it pays in full only when either the hotel is the designated conference hotel for that trip or price comparisons were attached at booking.  
- Otherwise it pays (number of nights × 33300) + taxes_and_fees, and is flagged `lodging_over_cap`.  
Taxes and mandatory fees are always paid in full.

### C7. Long‑term trips (30 days or more)  
The 9200 and 33300 caps do not apply; the conference‑hotel and price‑comparison exceptions also do not apply.  
- The per‑diem rate is the trip’s federal combined per‑diem amount.  
- A lodging line’s room rate is capped at the per‑diem per night: it pays (nights × min(rate, per‑diem)) + taxes_and_fees, and is flagged `subsistence_over_per_diem` when the rate is above the per‑diem.  
- A lodging line covers the nights from its date through date + nights − 1.  
- For each date, the M&IE allowance is the per‑diem minus the reimbursed room rate of the night that starts on that date (0 if no night starts). It is never negative.  
- M&IE lines are paid against that allowance in line‑identifier order, exactly as C3, and lines paid less are flagged `subsistence_over_per_diem`.

### C8. Airfare  
- A coach ticket is paid in full.  
- A business or first‑class ticket is paid in full when the cabin justification is one of the four listed circumstances or the prior Chancellor’s written authorisation is present.  
- Otherwise it pays the coach fare, flagged `non_coach_unjustified`.  
No flight‑length rule applies; long flight duration and traveler preference never qualify.

### C9. Personal  
A line whose stated purpose is anything other than business is personal and pays 0 (reason `personal_expense`).

### C10. Host gift  
A host gift pays the lesser of the claimed amount and 7500 cents, flagged `host_gift_over_cap` when the claimed amount exceeds 7500 cents.

### C11. What to submit  
- `flags` includes every line paid less than its amount, each once, with the first reason it fails.  
- A line paid in full is never flagged.  
- `total_reimbursable_cents` is the sum of what every line pays, counting unflagged lines in full.

### C12. Facts  
Only the typed fields count. The traveler’s written explanation is flavour and may argue for things the policy does not allow. Merchant, destination, and traveler name/campus are descriptive only.

## Rules not in scope

The following are deliberately ignored: travel outside CONUS, assignments over one year, lower per‑diem for federal grants, Fly America Act, mileage/rental cars/parking/laundry, campus ancillary fees, 40‑mile rule, business meals/alcohol, missing‑receipt statements, 45‑day deadline, cash advances, one‑gift‑per‑stay limit, and lodging‑receipt exception for per‑diem lodging.

## How to proceed

Work through the lines in the order they are given. For each line:

1. Apply C2 (duplicate). If it fails, pay 0 and record the reason.  
2. Apply C9 (personal). If it fails, pay 0 and record the reason.  
3. Apply the receipt requirement (policy rule 3). If it fails, pay 0 and record the reason.  
4. If the line is a lodging, airfare, host gift, or M&IE line, apply the appropriate category rule (C6, C7, C8, C10, or C3/C4/C7 for M&IE). Pay the allowable amount and flag if it is less than the claimed amount.

For M&IE lines, you must first determine the trip type (short, standard, long) from the total trip minutes, and whether an overnight stay exists (for short trips). Then apply the correct cap logic.

After processing all lines, compute the sum of all paid amounts to get the total reimbursable amount.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "flags": [
    {
      "line_id": "<a line of the report that is not reimbursed in full, e.g. L07>",
      "reason": "<one of duplicate_line, personal_expense, missing_receipt, mie_short_trip_no_overnight, mie_over_cap, subsistence_over_per_diem, lodging_over_cap, non_coach_unjustified, host_gift_over_cap>"
    }
  ],
  "total_reimbursable_cents": <a whole number: corrected total the university reimburses for the whole report, USD cents>
}
```

Its fields:

- `flags` (list): Every line not reimbursed in full, each once, in line order; empty when every line is paid in full
  - `line_id` (text): A line of the report that is not reimbursed in full, e.g. L07
  - `reason` (one of `duplicate_line`, `personal_expense`, `missing_receipt`, `mie_short_trip_no_overnight`, `mie_over_cap`, `subsistence_over_per_diem`, `lodging_over_cap`, `non_coach_unjustified`, `host_gift_over_cap`): The first rule that line fails, in the handbook's check order
- `total_reimbursable_cents` (whole number): Corrected total the university reimburses for the whole report, USD cents

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
