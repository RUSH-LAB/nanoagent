# [ ] supplier-invoice-match

Author:
Reviewer 1:
Reviewer 2:

Type:

Difficulty:
  - Reason:

Skill summary:

Background (non-technical general description):

## [ ] Task prompt

- Example:
- Natural or too structured:
  - Reason:

## [ ] Skills

- Tool bundle or custom:
  - Reason:
    - Why custom:
    - Why bundle:
- Unique and specific to the task prompt:
  - Reason:
- Reasonable:
  - Reason:
- Why this specific skill:
- Could other common skills do it:
  - Reason:

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable:
  - Reason:
- Too vague, what it would miss:
- Corner cases:

Feedback from human on verifiers:


## Updates from student PRs

### PR #67 (jwlieb, jwl10): Add five benchmark tasks for jwl10
- Merged: yes
- What changed: new task (the PR says it converts one of jwl10's original submissions; no review or submissions/ entry for it exists on this branch). Skill match-supplier-invoices (review pending supplier invoice lines against purchase orders, posted warehouse receipts and returns, and earlier AP approvals, deciding which to approve or hold, with reason codes); env/ with no dependencies; 10 cases, each with ap_approvals.csv, pending_invoice_lines.csv, purchase_orders.csv and receiving.csv; the answer is a saved invoice_review.csv; solver verifiers/match.py. Per the PR's Codex pilot: 4.0 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:
