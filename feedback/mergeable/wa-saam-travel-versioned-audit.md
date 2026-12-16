# [ ] wa-saam-travel-versioned-audit

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept, after a revision. Same job (apply an organization's real travel rules), here a Washington State travel voucher under the state's SAAM rules in force on each travel date. Revise first: as written it does not show the reimbursement itself, only five summary lines (the cabin, the mileage, a lodging label, whether same-day meals qualify, a total), with no meal amounts; it should give what the traveller is paid for each claimed item, what is cut and why, citing the SAAM rule, and the amount to pay. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, travel reimbursement

Difficulty: TBA
  - Reason: TBA

Skill summary: It audits a Washington State travel voucher under the version of the state's travel rules in force on the travel dates, working out the reimbursable cabin, mileage, lodging, meal eligibility and total

Background (non-technical general description): Washington State publishes the State Administrative and Accounting Manual (SAAM), which sets accounting rules for state agencies, including a chapter on reimbursing employee travel. State auditors and agency staff check travel vouchers against it, and its rates and rules change over time, so the date of travel matters. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Kenji Watanabe-Ross in Commerce's Creative Economy office is pushing back on how we'll treat his business seat. He led the studio-ceramics trade delegation to Tokyo and flew Japan Airlines 67, Seattle to Narita nonstop, in business, leaving at 12:40 pm on December 31, 2024, scheduled at 10 hours. The director approved business class on November 22, 2024, and the agency's state frequent-flyer miles are at zero. His hotels were direct-billed, so the voucher has no hotel nights and no drives. He writes: "The 8-hour rule takes effect the day after I left, and I was in the air at midnight, so I trust the new rule applies." Under SAAM chapter 10, does the business seat hold up, and what does his voucher come to?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows Washington State's travel chapter (SAAM Chapter 10) with the office's own clarifications and the rule versions by date
    - Why bundle: Any state agency auditor can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Washington State travel voucher, not just this one
- Reasonable: Yes
  - Reason: Vouchers have to be audited against the rules in force on the travel dates
- Why this specific skill: The rules changed over time and the skill says which version applies and settles the vague points
- Could other common skills do it: No
  - Reason: The version table and the clarifications exist only in the skill, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the cabin, mileage, lodging basis and amount, meals and total. The expected lines are computed by oracle() in rules.py from the voucher facts pasted per case from the prompt (voucher.py:answer), and the five lines are the ones in the skill's Output format
- Too vague, what it would miss: Not too vague; all five lines must match, so a wrong version, lodging step or total is rejected
- Corner cases: Lines are compared ignoring case (voucher.py:check_answer), so "Cabin: Tourist" is accepted; airports are a fixed table of five codes in voucher.py, and some pasted fields such as the return date are not in the prompt but no rule uses them

Feedback from human on verifiers:

TBA
