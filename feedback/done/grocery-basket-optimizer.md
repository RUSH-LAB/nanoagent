# [ ] grocery-basket-optimizer

Author: Wyatt Bellinger (WyattBellinger)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, grocery shopping

Difficulty: Medium
  - Reason: The agent has to compare every mix of package sizes within the limits, because the price per unit misleads and buying a bit more than needed can be cheaper, and it must count only products carrying every needed label, such as both organic and free range

Skill summary: A shopper pastes what their grocery app shows (each product's size, price, labels such as "free range" and "Limit 2 per order") and says what they need; it finds the cheapest mix of packages that covers the list, or says it cannot be done within the limits; for example, for 10 free-range eggs a 4-pack and a 6-pack ($3.50) beat the 12-pack ($4.30), and for 2 kg of flour two 1 kg bags ($3.60) beat one 2 kg bag ($3.90), even though the bigger packs look cheaper per unit

Background (non-technical general description): Online grocery shops list many products in different package sizes and prices, some with labels such as organic or gluten free, and often with a limit on how many can be ordered. A shopper wants the cheapest order that still covers the whole list. This is the kind of everyday planning a shopping assistant or budget-conscious household would want done

## [ ] Task prompt

- Example: Doing the grocery order for this weekend's baking. I need 10 free-range eggs, 1.5 litres of lactose-free milk and 2 kg of flour. I copied what the app shows into the attached file, they've got per-order limits on a lot of things this week. What's the cheapest way to get it all?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone ordering groceries can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any grocery order from search results in this format
- Reasonable: Yes
  - Reason: People do want the cheapest order that covers a list when the unit prices mislead and there are per-order limits
- Why this specific skill: The rules for which products count (only under the item's search, every label needed) and whole packages with limits are in the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the order the prompt asks for. The cheapest total is computed from the case's search-results.txt by a full enumeration in verifiers/basket.py and grocery.py, with the needs pasted from each prompt. Any order at the cheapest cost is accepted if it follows the skill's rules. The quantity lines, total with the currency symbol and Not possible are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it recomputes the order's cost, rejects wrong labels, over limits and uncovered items, and requires the exact cheapest total
- Corner cases: Case 001: the eggs come to $3.50 (a 4-pack and a 6-pack, not the 12-pack at $4.30) and the flour to $3.60 (two 1 kg bags, not the 2 kg bag at $3.90), $10.80 in all; the milk ties (the 1.5 L carton or 1 L plus 500 ml, both $3.70), and any order at the lowest total is accepted. Case 003 is not possible within the limits. A product name must match the listing exactly and each product may appear once (grocery.py:100 onwards), so a right order written with a shortened name is rejected. The needs are pasted by hand in each verifier, so a wrong paste would make the key wrong

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #100 (WyattBellinger, wb20): Wb20 task cases
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/006-010/ (a search-results .txt each) and verifiers/verifier_006-010.py added, each using the task's shared solver; skill, solver and cases 001-005 unchanged. 006 everything gluten free for a guest with coeliac disease; 007 milk, oat milk for a vegan flatmate and granola; 008 organic vegetables only, in one order; 009 a bulk pantry stock-up in kilos, litres and cans; 010 a youth-club barbecue with halal sausages and minimum counts
- Review points it touches: Verifier, Corner cases: adds a dietary filter on every item (006, 008, 010), one filter on one item only (007) and quantities in mixed units (009). Task prompt: five more prompts
- Your update:
