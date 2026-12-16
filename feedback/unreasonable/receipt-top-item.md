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
