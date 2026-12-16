# [ ] supplier-invoice-match

**Decision (suggested by AI): revise-needed. A three-way match of supplier invoices against POs, receipts and earlier AP approvals is real accounts-payable work, every rule is stated in the skill and the verifier computes the answer from the case's own CSVs; but case 010 is an empty batch whose answer is the header alone, so no mistake can change it, and 001 approves everything**

Author: Jacob Lieb (jwlieb, jwl10)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: accounts payable, three-way match

Difficulty: Easy
  - Reason: Each case has one to three invoice lines and every step is a stated rule (posted movements only, cap at ordered, minus approved non-void AP, floor at zero, compare price in cents); the traps are a pending receipt or return (002, 008), a return plus earlier approvals (003), a voided approval (006), an over-receipt (007) and zero or negative quantities (009). The PR's Codex pilot got 10/10 with 4.0 tool calls on average

Skill summary: An AP clerk about to release a payment batch attaches the purchase order, warehouse receiving and AP approval exports with the pending supplier invoice lines and asks which lines to hold; it matches each line to its PO line (unknown_po_line or supplier_mismatch stop there), takes posted receipts minus posted returns capped at the ordered quantity, minus earlier approved (not void) AP quantities floored at zero, and holds for invalid_quantity, quantity_over_available or price_mismatch, saving invoice_review.csv; for example, a shelving bill for 20 racks where 80 were received, 5 returned and 60 already paid has only 15 left to bill and is held

Background (non-technical general description): Before a company pays a supplier's bill, accounts payable checks it against what was ordered and what actually arrived (the "three-way match"). A bill is held if it charges for more than was received and not yet paid, uses a different price than the order, or points at an order line that does not exist or belongs to another supplier. AP clerks and bookkeepers in any business that buys on purchase orders do this every payment run

## [ ] Task prompt

- Example: Receiving says the second pallet is still on the truck. Please review the pending lab supply invoice and mark any lines AP should hold.
- Natural or too structured: Natural
  - Reason: Short requests with the four exports attached, the way a clerk would ask a colleague; no rules restated. Several prompts name the case's trap ("the second pallet is still on the truck" in 002, "we voided the first bill" in 006, "an extra box on the dock" in 007, "might be empty" in 010), but the skill still decides how each is handled

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any business paying supplier bills on purchase orders can use it with exports in this shape, and it works with other skills
- Unique and specific to the task prompt: No
  - Reason: It covers any PO, receiving, AP approval and pending invoice exports with these columns, not one company
- Reasonable: Yes
  - Reason: The three-way match with returns, partial receipts and earlier payments is the standard AP control before payment; reason codes and a review file are how AP teams record holds
- Why this specific skill: It fixes the choices a reviewer could make differently: only posted movements count, received is capped at ordered, void approvals are ignored, available is floored at zero, all reasons are listed, and the diagnostics stay blank on unknown or mismatched lines
- Could other common skills do it: Partly
  - Reason: A general invoice-matching skill would catch the price and quantity holds, but could count pending receipts, pay for over-received units or stop at the first reason

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/match.py answer() (:25-59) recomputes the review from the case's four CSVs (posted receipts minus posted returns, min with ordered, minus approved AP, max 0, exact cents price) and check_answer() (:62-77) compares invoice_review.csv row by row with the expected rows. Every rule it applies is stated in SKILL.md
- Too vague, what it would miss: Not too vague; it compares the header, every row, the order, the decision, the sorted reason codes and both diagnostics exactly
- Corner cases: Cells are stripped and blank rows and a UTF-8 BOM are tolerated on the run's side only; a header written differently, "24.0" for a quantity or reason codes in another order are rejected, which the skill's Output format states. Any movement that is not "receipt" counts as a return (:31) and only status "approved" counts in AP (:35); the cases use only receipt/return and approved/void, so this matches the skill. Case 010 expects the header alone

Feedback from human on verifiers:


## Updates from student PRs

### PR #67 (jwlieb, jwl10): Add five benchmark tasks for jwl10
- Merged: yes
- What changed: new task (the PR says it converts one of jwl10's original submissions; no review or submissions/ entry for it exists on this branch). Skill match-supplier-invoices (review pending supplier invoice lines against purchase orders, posted warehouse receipts and returns, and earlier AP approvals, deciding which to approve or hold, with reason codes); env/ with no dependencies; 10 cases, each with ap_approvals.csv, pending_invoice_lines.csv, purchase_orders.csv and receiving.csv; the answer is a saved invoice_review.csv; solver verifiers/match.py. Per the PR's Codex pilot: 4.0 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, each one or two invoices with two or three lines. 001 everything matches (all approve); 002 a pending receipt not counted; 003 a posted return plus earlier approvals (15 left, and 0 left on line 20); 004 price mismatches, one with a short receipt; 005 a supplier mismatch and an unknown PO line; 006 a void approval ignored; 007 over-receipt capped at ordered; 008 a pending return ignored and a posted return floored at zero; 009 zero and negative quantities, a price change and a line never received; 010 an empty pending batch. 006-010 each add a rule 001-005 do not test, and the data is hand-made but plausible (supplier codes, PO/GR/RT numbers, cents). Weak: 010 is degenerate (header only; any review that writes the header passes) and 001 is an all-approve baseline whose only plausible mistake is the format
- New problems: 010 breaks the no-degenerate-cases rule (use-cases/files/010/pending_invoice_lines.csv has no rows). The data is synthetic and tiny (two or three lines per batch). `./run.sh check task=supplier-invoice-match` fails only on the expected "exactly 001.json ... 005.json" line
- **Suggested decision: revise-needed** — move from new to revise-needed: the task, skill and code-computed verifier are sound, but 010 should be replaced with a non-empty batch whose answer a plausible mistake changes (and 001 given a trap), then it can go to done.
