---
name: check-constraints
description: Check a proposed portfolio allocation against an investor's limits and list every rule it breaks, with the holding, sector or line each one is about.
---

# Check an allocation against investor limits

You get the investor's limits (largest weight of one holding, largest total weight of one sector, smallest cash weight, the tickers they allow) and a proposed allocation: each holding's ticker, sector and weight (0.25 means 25%), plus a cash weight.

## The six rules

| Rule | Broken when | Subject |
|---|---|---|
| `max-position` | a holding's weight is above the largest allowed position | its ticker |
| `max-sector` | a sector's total weight (the sum of its holdings' weights) is above the largest allowed sector | the sector |
| `min-cash` | the cash weight is below the smallest allowed cash | `CASH` |
| `disallowed-ticker` | a held ticker is not in the allowed list | its ticker |
| `negative-weight` | a holding's weight is below 0 | its ticker |
| `weights-sum` | all holding weights plus cash differ from 1 by more than 0.000001 | `PORTFOLIO` |

- A value exactly at its limit is fine: 0.25 against a limit of 0.25 is not a violation. Sums of decimal weights pick up floating-point noise (0.15 + 0.15 + 0.15 is not exactly 0.45 in binary), so add weights exactly (as decimals, or round sums to 12 decimals) and treat anything within 0.000000001 of a limit as at the limit.
- Check every holding against every rule: one holding can break several (say `max-position` and `disallowed-ticker`).
- Report each rule and subject once.
- An allocation with no holdings (all cash) is checked the same way.
- The allocation is compliant only when nothing is broken.

## Output format

Explain what you found, then end the reply with the result inside `<answer>` and `</answer>`: first `Compliant: yes` or `Compliant: no`, then one line per violation, `Violation: ` then the rule name as above and the subject:

```
Compliant: no
Violation: max-position ABCD
Violation: min-cash CASH
```

The violation lines may come in any order, each rule and subject once. When the allocation is compliant, the block holds only `Compliant: yes`. Nothing else goes inside the block.
