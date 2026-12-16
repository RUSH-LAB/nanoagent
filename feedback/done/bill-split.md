# [ ] bill-split

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, restaurant billing

Difficulty: Medium
  - Reason: The work is one exact-fraction script following the steps in the skill, with no files to read; the traps are the order of coupon, tax and tip, the treated guest, the person who ordered nothing and the cent-rounding rule

Skill summary: After a group meal, it works out how much each person owes, to the cent, so that the amounts add up exactly to the bill

Background (non-technical general description): When friends eat out together, splitting the bill fairly is fiddly: each person pays for what they ate, dishes that several people shared are divided between them, and tax and tip are added on top. There can also be a coupon for some dishes, a different tax on drinks, or a friend whose meal the others pay for, such as on their birthday. Rounding each share to the cent can leave the total a cent or two off, so someone has to absorb the difference. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: Three of us got pizza last night and I want to pay everyone back fairly. Priya and Tom split a margherita pizza for $18, Wes had a caesar salad for $11.50, and all three of us shared garlic knots for $7. Tax is 8.875% and we tipped 20%. What does each person owe?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who eats out in a group can use it, and it can work together with other money skills
- Unique and specific to the task prompt: No
  - Reason: It works for any group bill with shared dishes
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It turns a casual description of a group meal into exact shares that add up to the bill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each person's share and the total. The expected answer is computed with exact fractions in rules.py from the bill as each verifier writes it out from the prompt. Every rule and the A to Z answer format are in the skill
- Too vague, what it would miss: Not too vague; it compares every line to the cent, including who gets the extra cents
- Corner cases: Ties are broken with Python's name order (capitals before lowercase, accents last) while the skill says A to Z, which differs only for odd names. In case 002 the agent must work out that "I" is Marcus; a wrong reading fails. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #56 (23saraw, NetID not given in the PR; Sara Wan): Add use cases 006-010 to bill-split, meal-plan-grocery, schema-call-check, tool-index and word-guess
- Merged: yes
- What changed: added use cases 006-010, each with restaurants' emailed receipts (.eml: Osteria Lucca; Halyard bar tab and dinner check together in 007; Red Lantern Hot Pot; Cellar Door Wine Bar; Foundry Ale House); prices, quantities, tax rates and promos are read from the receipts by a new shared reader verifiers/emailed.py, and who had what is typed from the prompt. Skill, cases 001-005 and bill.py unchanged.
- Review points it touches:
  - Task prompt: the new cases attach receipts instead of stating prices in the prompt.
  - Verifier: EXPECTED for 006-010 is computed from the .eml files; new cases include a promo on one receipt section only, food and liquor taxed separately, a treated birthday guest and A to Z ties in rounding. The review's corner case on Python's name order for ties is unchanged.
  - Difficulty (medium): PR's Codex pilot 20/20 right over two repeats, 3.9 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: PR #56 only adds cases 006-010 and a receipt reader; skill, 001-005, bill.py and rules.py are unchanged. |
| Task prompt | Natural; prices, tax and tip stated in the prompt | Natural: "Can you work out what everyone owes me for Friday's dinner at Osteria Lucca? I put the whole thing on my card and the receipt email is in this folder." Prices, tax rates and promos now come from attached .eml receipts; only who had what and the tip are in the prompt. |
| Skills | One general split-bill skill: coupon, food/alcohol tax, tip before coupon, treat, A to Z cent rounding | Unchanged. It says nothing about reading receipts or combining two checks (case 007), which the cases handle without a new rule. |
| Verifier | Exact fractions in rules.py from the bill each verifier types out from the prompt | Still code: emailed.py parses item lines, tax rates and the promo from the case's own .eml; verifiers type only who shared each line, the tip and the 009 voucher's items (all from the prompt). No rule beyond the skill. |
| Use cases | 001-005 | 001-010. New ones differ in substance: 006 promo on one receipt section only (focaccia excluded), 007 two receipts, a late arrival and a treated birthday guest, 008 even split testing A to Z ties, 009 dollar voucher on two items and a $0.00 guest, 010 seven people, food/liquor taxes, treated guest. Real-looking receipts, no template. 008 is the weakest: one equal four-way split, only the tie-break is tested. |
| Difficulty | Medium | Still medium; the PR's Codex pilot was 20/20 right over two repeats, 3.9 mean tool calls. Reading receipts adds little. |

- Open points from the staff review: Python's name order for ties vs the skill's "A to Z": still open, `tasks/bill-split/verifiers/rules.py:57` and `bill.py:26` use plain `sorted`; no new case has names where it differs (008: Abby, Ines, Mateo, Zhou). Case 002 "I" is Marcus: unchanged.
- New problems: case 007's expected total is $366.09 (exact sum over both receipts, rounded once), but the two receipts charged $76.83 + $289.25 = $366.08 (`use-cases/files/007/*.eml`); the shares the verifier wants exceed what Beatriz actually paid by one cent, and an agent that splits each receipt separately and adds them fails. The skill's rounding rule supports $366.09, so this is a realism nit, not a verifier bug. Otherwise none; `./run.sh check task=bill-split` reports only the expected 001-005 count line, and all ten verifiers load.
- **Suggested decision: done** — The new cases are natural, read real-looking receipts through deterministic code and test the skill's rules in new combinations; the 007 one-cent gap could be removed by making its two-receipt totals agree with the single-rounding rule.
