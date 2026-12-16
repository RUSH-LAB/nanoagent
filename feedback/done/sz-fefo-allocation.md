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
