# [ ] receipt-top-item

**Decision: Drop. Too trivial to need a skill: reading one clean, computer-drawn receipt from a made-up store and picking its biggest line (less a coupon printed under it) is something any model does without help**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, receipt scanning

Skill summary: It reads a photo of a store receipt and finds the item the shopper spent the most on once any printed discounts are taken off

Background (non-technical general description): Store receipts list each purchased item with its price, and sometimes a quantity or weight line and coupons or discounts printed under the item. Shoppers who want to cut their grocery spending look at which item cost the most after discounts

## [ ] Task prompt

- Example: Trying to cut my grocery bill. Looking at this receipt, which item cost me the most?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a store receipt can use it, and it can work together with other skills such as budgeting
- Unique and specific to the task prompt: No
  - Reason: It works for any receipt photo, not just these five
- Reasonable: No
  - Reason: Too trivial to need a skill: any model reads a receipt and picks the biggest line
- Why this specific skill: It says how to read item lines, quantity and weight lines and discounts under an item, and which lines are not items
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the item and its cost. The expected answer is computed from the receipt data the photo was drawn from (receipts.py), and it fails if two items tie. The two-line answer format is in the skill
- Too vague, what it would miss: Not too vague; it compares the item name and the cost exactly, so the dearest shelf price or the largest quantity is rejected
- Corner cases: The comparison is exact text. Another case for the name, a dollar sign or a cost like 12.9 instead of 12.90 is rejected, though the skill asks for the name as printed and two decimals

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: no: the PR is one commit across ten tasks and cannot be merged in part, and most of it does not make sense on this branch. It adds cases to caption-writer, which the staff dropped and deleted from tasks/ after the PR's base (c6c2e1943, listed in submissions/invalid.json), so merging would re-create a partial task folder; it adds cases to six tasks the staff review dropped (photo-editor, receipt-top-item, svg-chart-qa in unreasonable/; puzzle-solver, shape-scene-qa, tic-tac-toe-best-move in visual-game/ with Decision: Drop) without addressing the drop reasons; and the new tsp-map cases keep stops as metres on a grid, which the tsp-map Revise decision rules out. Its checks themselves pass (10-case check on pr-64: cinema-seat-map, mnist-math and tsp-map pass every check on all 10 cases).
- What changed: cases 006-010 added (a receipt.jpg each); verifiers/receipts.py gains receipts 006-010 typed in as what the photos show, and a cashback field printed under the total (006 a deli where the dearest per-pound item is small and the winner a quantity line, 007 a general store where a taxed item would win with tax added). Receipts 001-005 unchanged; per the PR, photos rendered with the staff's generator from aca283138.
- Review points it touches: Decision: the drop (too trivial to need a skill: picking the biggest line of one clean, computer-drawn receipt from a made-up store) is not addressed: the new cases are more computer-drawn receipts.
- Your update:
