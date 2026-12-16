# [ ] invoice-reconciliation

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, invoicing

Difficulty: Easy
  - Reason: Each balance is the billed amount minus the payments on that invoice; the only traps are counting a refund (a negative payment) as money sent back, keeping an overpayment as a negative balance, and listing unpaid and fully paid invoices too

Skill summary: A small business owner closing the month attaches the invoices they sent and the payments they received, both exported from their accounting app, and asks what is still owed on each invoice; it takes each invoice's billed amount minus everything paid on it; for example, a dental office billed $480.00 and paid $200 and then $150 still owes $130.00, a refund sent back to a customer raises the balance again, and a customer who paid too much shows a negative balance (a credit)

Background (non-technical general description): Businesses send invoices to customers and record payments as they arrive, and bookkeepers regularly reconcile the two to see what each customer still owes. This is complicated by partial payments, refunds and overpayments. Small businesses, accountants and finance teams do this work routinely

## [ ] Task prompt

- Example: I'm trying to close out October. I've attached the invoice and payment exports from our accounting app. Can you tell me where each invoice stands?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any business can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any invoice and payment exports in this format
- Reasonable: Yes
  - Reason: Closing the books needs each invoice's balance, with refunds and overpayments
- Why this specific skill: The refund, overpayment and report every invoice rules are in the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the balances the prompt asks for. The expected lines are computed from the case's two CSVs in cents in verifiers/ledger.py. The invoice balance lines, their order, the minus sign and two decimals are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every invoice's line exactly and in order
- Corner cases: A balance written as -0.00 or 0 would be rejected, which matches the skill's two decimals. The answer's lines are whitespace normalized only on the run's side. Payments are matched by invoice number only, so a payment row whose Customer differs from the invoice's is still counted

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #85 (JamesVescovo24, jv88): jv88: extend and validate five tasks with cases 006–010

- Merged: yes (the merge keeps staff's removal of dependency-ordering)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) with overlapping payment exports, payment references and a file of corrections; SKILL.md gains rules 7–9 (references, corrections, other invoices), widens rule 2 to deposits and signed credit transfers and adds that several payment files may come; the solver verifiers/ledger.py implements them
- Review points it touches: Skills: three new rules and a wider refund rule. Verifier: solver changed for them; the 10-case check passes on the merged branch. Difficulty (Easy): PR reports Codex 10/10 right, 4.30 mean tool calls
- Your update:
