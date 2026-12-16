# [ ] sz-reference-reconcile

**Decision: Mergeable into invoice-reconciliation, which is kept. Same job (match two sets of financial records and find where they disagree), here the month-end bank reconciliation: the bank statement against the books' cash account by payment reference, with both sides, the difference for each reference and the total gap. The author gets credit**

Author: Shitian Zhao (zhaoshitian)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, bookkeeping

Difficulty: TBA
  - Reason: TBA

Skill summary: It compares a bank statement against the ledger's cash account by payment reference, showing what each side has for every reference, the difference between them, and the total gap

Background (non-technical general description): Bank reconciliation is a routine bookkeeping job in which a business compares its bank statement with its own accounting ledger to find where the two disagree, such as unmatched or split payments. Bookkeepers and accountants do it at every month end, matching entries by the payment reference

## [ ] Task prompt

- Example: Month end for {{-1m|%B}}. Can you reconcile the bank statement against our ledger by payment reference? Both exports are attached. I need to see where they don't agree and the total gap.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the bank statement and ledger exports have a Reference and a signed Amount column, and it follows one set of reconciliation rules (add up all rows of a reference, show none for a missing side, total gap ignores signs)
    - Why bundle: Any bookkeeper can use it for a month-end bank rec, and it can work together with other accounting skills
- Unique and specific to the task prompt: No
  - Reason: It works for any bank statement and ledger export pair, not just this month or these references
- Reasonable: Yes
  - Reason: It is a real need: bookkeepers reconcile the bank against the ledger every month end
- Why this specific skill: The matching depends on its own rules: group by exact reference, none is different from 0.00, and the total gap adds up the sizes of the differences
- Could other common skills do it: No
  - Reason: Without the skill the agent would not know to sum split payments and reversals per reference, keep matched lines, or add the differences ignoring signs

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the reference lines and the total gap the prompt asks for. The expected lines are computed by operation.expected (recon.py:36) from the case's own two CSVs, not pasted. Alphabetical order, none, two decimals and the Total line are all stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line and the total exactly (recon.py:52-58), and rejects extra lines
- Corner cases: The order is Python's code point sort (operation.py:28), while the skill only says alphabetical, so a lowercase reference or one with _ against - would sort differently from what a person expects. All references in the cases are upper case with the same pattern, so none found in the data

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #105 (haotianxia, sz128): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/006-010/ (bank_statement.csv, ledger.csv) and verifiers/verifier_006-010.py added, each using the shared solver; skill, solver and cases 001-005 unchanged. 006 a payment split over several transfers; 007 a payment and its reversal; 008 a reference on one side only; 009 references one character apart and a difference of a cent; 010 an empty bank statement
- Review points it touches: Verifier, Corner cases: adds split payments (006), near-identical references (009) and an empty statement (010); 007 repeats 002's debit-and-return netting to 0.00 and 008 repeats 004's swapped amounts. Task prompt: five more prompts; 007's 'which references really have entries on each side even when they net to zero' restates a skill rule
- Your update:
