# [ ] pc-payment-ledger

**Decision: Mergeable into invoice-reconciliation, which is kept. Same job (a small business closing the month works out what is still owed on each item, expected minus paid), here a clinic's insurance claims instead of invoices; its traps (a payment file loaded twice, payments after the close date, insurer takebacks) can join the merged task as more cases. The author gets credit**

Author: Zihe Liu (ZiheLiu0424)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, medical billing

Difficulty: TBA
  - Reason: TBA

Skill summary: It reconciles the insurer payments posted against a practice's open claims at month-end, including takebacks and payment files received twice, into each claim's status and remaining balance

Background (non-technical general description): Medical practices bill insurance companies for patient care, and the insurers then send payments, sometimes with takebacks (reversals) later. At each month-end close, the practice's billing staff reconcile what was paid against what each claim was expected to bring in, to see which claims are settled and which are still owed money

## [ ] Task prompt

- Example: Doing the {{-1m|%B}} close for the clinic. Attached are the open claims report and the payment postings export. Can you reconcile insurer payments against what we expected on each claim as of {{+0m-1d|%b %-d}} and tell me which are short, over or balanced?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the billing system's open-claims and posting exports and follows the practice's close rules, such as counting a repeated ERA row once
    - Why bundle: Anyone who closes a month of insurance payments can use it, and it can work together with other billing skills
- Unique and specific to the task prompt: No
  - Reason: It works for any month-end reconciliation of these two reports
- Reasonable: Yes
  - Reason: A practice has to know which claims are short, over or balanced at each close
- Why this specific skill: The duplicate, close date and reversal rules, and the denied claim at zero, are written only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent would not know that identical posting IDs count once or that the close date is included, and the answer format is only there

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each claim's status and balance, as the prompt asks. The expected lines come from a reconcile_ledger solver in core.py and ledger.py run on the case's CSVs with the close date from the run date, not pasted. The line format and minus sign are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; every line is compared exactly, so a missed duplicate, a counted post-close posting or an uncancelled takeback is rejected
- Corner cases: Lines are compared exactly after strip, so "balance  42.50" with two spaces or "$42.50" fails. The solver raises on a reversal posted before its payment or one that does not match, so such data would break the verifier. Negative balances use a plain minus sign

Feedback from human on verifiers:

TBA
