# [ ] sz-fefo-allocation

Author: Shitian Zhao (zhaoshitian)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, warehouse stock

Difficulty: Easy
  - Reason: Leave out the batches expired before the ship day, sort the rest by expiry date and take until the order is filled; the traps are the order going by expiry rather than by date received, a batch expiring on the ship day itself still shipping, other items in the same list, and an order that cannot be filled or has nothing that can ship

Skill summary: A pharmacy, food distributor or small warehouse has to ship an order of something perishable (saline, yogurt, insulin pens, orange juice) and keeps a list of its batches with their expiry dates and how much is left; it says which batches to pull and how many from each, the ones expiring soonest first and never one already expired by the ship day, and how many units are missing if stock runs short; for example, 45 cases of saline come from six batches with 3 cases short, and the hand sanitiser cannot ship at all because every batch has expired

Background (non-technical general description): FEFO means first expiry, first out, a warehouse practice for perishable goods such as food and medicine in which the stock closest to its expiry date is shipped first. A warehouse planner uses it to choose which lots fill an order and to see whether stock falls short

## [ ] Task prompt

- Example: We've got an order for 45 cases of the 500 ml saline going out on Friday the 12th. Which lots should the pickers pull, and how many from each? Our lot inventory export is attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this warehouse's lot export (Item, Lot, Received, Expiry Date, On Hand) and its same-day tie-break by lot number
    - Why bundle: Any warehouse planner with a lot export can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any order from this kind of export
- Reasonable: Yes
  - Reason: Planners do pick stock by expiry date and need the shortage
- Why this specific skill: It says the expiry date counts as eligible on the ship day, received dates are ignored and ties go by lot number
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the lots, units and shortage. The expected pick is computed from the case's lot_inventory.csv by a solver (operation.py expected), with the item code, quantity and ship date typed in from the prompt. The format is in the skill
- Too vague, what it would miss: Not too vague; every line is compared exactly, in picking order
- Corner cases: Lot numbers in a tie are sorted as text, which matches the skill only while lots have the same length. A prompt naming an item by a description is matched by hand to the item code, so a wrong code would not show. Case 002's prompt says the export is "from the WMS", a warehouse system that would already do the allocation; reword it as the shop's own lot sheet

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #105 (haotianxia, sz128): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/001-005.json: each prompt now names the year of the ship day ('Friday the 12th' became 'March 12, 2027'), which their verifiers already assumed; their answers are unchanged. use-cases/006-010.json with files/ and verifiers/verifier_006-010.py added, each using the shared solver; skill and solver unchanged. Lots with the same expiry date; a lot expiring on the ship day; a lot with nothing on hand and the same product in another pack size; an order that cannot be filled, one partly filled, one filled exactly
- Review points it touches: Task prompt: 001-005 now state the full ship date; five more prompts. Verifier, Corner cases: adds equal expiry dates, expiry on the ship day and a zero-stock lot
- Your update:
