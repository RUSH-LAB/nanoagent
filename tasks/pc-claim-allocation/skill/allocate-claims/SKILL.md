---
name: allocate-claims
description: Split a health or auto insurance claim's allowed cost between the insurer and the patient after deductible, coinsurance and the per-claim cap.
---

# Allocating a claim between insurer and patient

Each claim has line items with a billed and an allowed amount (from an EOB, a repair estimate, an itemized bill or a claims export), and plan terms: the deductible, how much of it is already used, the coinsurance rate and the insurer's per-claim cap. Claims are independent: never combine them. Work in whole cents.

## Steps for one claim

1. **Allowed total**: add up the lines' allowed amounts. The billed amounts don't enter the split: the difference between billed and allowed is neither the insurer's nor the patient's share here.
2. **Remaining deductible**:
   - Health: the deductible minus what is already used this year, never below zero.
   - Auto: the deductible applies in full to every event. Deductible paid on earlier claims does not reduce it.
3. **Deductible share**: the smaller of the allowed total and the remaining deductible. The patient pays it.
4. **Coinsurance** (health only; auto has none): (allowed total − deductible share) × the coinsurance rate, rounded once to the nearest cent with an exact half cent rounding up.
5. **Insurer before the cap**: allowed total − deductible share − coinsurance. The insurer pays that or the cap, whichever is smaller.
6. **Patient**: allowed total − what the insurer pays. Check that the two add up to the allowed total.

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, one line per claim in the order the claims are given:

```
<answer>
CLM-1001: insurer 1234.56, patient 210.00
</answer>
```

Each line is the claim's number as given, then the insurer's and the patient's amounts in dollars with two decimals and no thousands separators.
