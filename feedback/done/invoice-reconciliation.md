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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: the new cases keep the same job and answer format and add stated rules for multi-file payments |
| Task prompt | Natural: "I'm trying to close out October. I've attached the invoice and payment exports…" | Still natural: 009 "Our bookkeeper discovered several mistakes in the original payment export, including incorrect payment amounts and payments assigned to the wrong invoices. I've attached the original export and a newer corrections file…" reads like a real request. The prompts of 008 and 009 point at the trap (overlap, corrections), and the skill rule still decides how to handle it |
| Skills | Rules 1–6: balance, refunds, overpayments, every invoice, cents, invoice numbers | Rule 2 now covers deposits (even before the invoice date) and signed credit transfers. New rules: 7 (one payment per reference across exports), 8 (a correction replaces the whole payment with the same reference), 9 (leave out payments for invoices not listed). Rule 1 adds that identical rows without references are separate payments (SKILL.md:17-34) |
| Verifier | Expected lines computed in cents from the case's two CSVs in ledger.py | Still computed by code from the case's own files: `received()` merges the exports, dedups by Reference and applies corrections (ledger.py:52-72), and now uses `Fraction` and rejects fractions of a cent. Each rule it applies is stated in the skill. The per-case export and corrections file names are hardcoded in `EXPORTS`/`CORRECTIONS` (ledger.py:16-21), not read from the case JSON |
| Use cases | 001-005 | 001-010. The new cases differ in substance: 006 a 16-invoice installment ledger with leading-zero numbers and two identical rows on 004871 that both count; 007 quarterly exports with payments on prior-year invoices (LM-25xxx) left out; 008 overlapping exports with shared references, plus different references with equal amounts (PMT-60426/60427, 60511/60512); 009 a corrections file that changes amounts, invoices and a refund's sign (T-5126, T-5164, T-5169); 010 venue deposits, refunds and credit transfers, including a 0.00 invoice. The data is realistic and not from a template. The weakest is 006, whose only new trap beyond 001-005 is the identical-row rule |
| Difficulty | Easy | Easy to medium. 008 and 009 need dedup and correction logic, but each step is a stated rule. The PR reports Codex 10/10 |

- Open points from the staff review: The verifier corner cases it noted are unchanged. A balance of -0.00 or 0 is still rejected (ledger.py:84 formatting). Payments are still matched by invoice only, not by customer; the 009 correction T-5164 moves a payment from Halberd's invoice to Juno's, which is consistent with that. "Feedback from human on verifiers" is still TBA.
- New problems: none. Minor: the 006 rows on 004871 (same date, method and amount) look like a duplicate to a real bookkeeper, but rule 1 states that they count twice, so the case tests instruction following. `./run.sh check task=invoice-reconciliation` fails only on the 001–005 count line, as expected for a 10-case task.
- **Suggested decision: done**: The PR adds five distinct, realistic cases, each with a rule stated in the skill and checked by deterministic code. Nothing raised in the staff review got worse.
