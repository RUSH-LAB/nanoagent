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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (checkbox unticked, no decision line); Medium difficulty, bundle skill | Still holds: PR #100 only added cases 006-010 and their verifiers; skill, basket.py, grocery.py and 001-005 are unchanged |
| Task prompt | Natural (001: baking order, eggs/milk/flour, app listing attached) | 006: "My friend who has coeliac disease is staying with us next week, so everything I buy for the house has to be gluten free. I need a kilo of pasta, 250 ml of soy sauce..." Natural; the reason for each label (coeliac guest, organic baby food, halal + coeliac barbecue) is given as a person would |
| Skills | plan-grocery-order: items only from their own search, every label from the label lines, whole packages within limits, compare all combinations, `<answer>` lines | Unchanged (git diff 5e473e8e4 HEAD touches no skill file) |
| Verifier | Code: full enumeration over the case's listing, any order at the lowest total accepted, exact names | Same shared grocery.py; verifier_006-010 only paste NEEDS and the file name. I checked each NEEDS against its prompt: all five match. Expected totals: 006 £8.40, 007 €11.75, 008 Not possible, 009 $43.40, 010 €28.70. No new rule beyond the skill |
| Use cases | 001-005 | 001-010. Each new case has its own trap that changes the answer: 006 "Corn & Rice Fusilli" has no Gluten free label (£2.00 vs £2.80) and the 500 ml gluten-free soy sauce looks cheaper per litre; 007 the €1.45 vegan oat drink is listed under "milk", not "oat milk"; 008 organic carrots top out at 750 g, so not possible; 009 the 10 kg rice beats 2+2+1 kg and loose cans beat the 12-pack; 010 sausages need Halal and Gluten free (the cheapest pork sausages and halal beef sausages each lack one). Different listings and stores ($, £, €). Weak spots: 008 repeats 003's "can I get it all in one order? → Not possible" pattern, and 009 has no labels, so it only tests the combination search |
| Difficulty | Medium | Medium: same rules; 009 and 010 have the most packages to combine (11 and 9 products) but stay small |

- Open points from the staff review: (1) A product name must match the listing exactly, so a shortened name fails: still open, by design (grocery.py:114-118); the skill says "name and size exactly as listed" (SKILL.md Output format). (2) The needs are pasted into each verifier by hand: still the case, and now ten times (verifier_006-010.py:6); all ten match their prompts.
- New problems: none that block the task. Minor points: 007's oat-drink trap goes against what the flatmate would want (a cheaper vegan oat drink found under "milk"), but SKILL.md:14 states the rule, so it is a fair instruction-following test. The PR section above says 007 has "one filter on one item only", but verifier_007.py:6 sets no label on any item (every oat milk listed is Vegan, so it makes no difference).
- **Suggested decision: done** — The skill and verifier are unchanged, the five new cases are code-computed from their own listings with NEEDS that match the prompts, and each has a trap that changes its answer.
