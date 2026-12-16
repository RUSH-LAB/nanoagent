# [ ] pc-coverage-timeline

**Decision: Mergeable into pc-claim-allocation, which is being revised. The situation is real (which deductible, coinsurance and limit applied on the date of loss after the policy changed at renewal or by an amendment), and it is the first step of the same policyholder question pc-claim-allocation answers next (what the insurer pays and what I owe), so the two become one insurance skill. Ask it from the policyholder's side, with their own declarations pages and amendment letters instead of three exports from the insurer's admin system, and use real policy rules for overlapping records instead of the author's own. The author gets credit**

Author: Zihe Liu (ZiheLiu0424)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, insurance coverage

Difficulty: TBA
  - Reason: TBA

Skill summary: It works out which version of a policy and which deductible, coinsurance and limit applied to each insurance claim on the date of loss, taking later changes to the policy into account

Background (non-technical general description): An insurance policy can change over time, through new versions at renewal and endorsements (amendments) that alter terms such as the deductible or coverage limit. To handle a claim, the insurer has to find which terms were in force on the date of the loss, not today's. Claims and policy administration staff do this work

## [ ] Task prompt

- Example: I'm closing out the Q3 auto claims. Attached are the policy admin exports: the policy versions, the endorsements and the claims. For each claim, which version applies, and what were the deductible, coinsurance and limit on the loss date?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the policy admin system's three exports and follows its rules for overlapping versions and conflicting endorsements
    - Why bundle: Anyone who adjudicates or audits insurance claims can use it, and it can work together with other claims skills
- Unique and specific to the task prompt: No
  - Reason: It works for any claim list checked against policy versions and endorsements
- Reasonable: Yes
  - Reason: Adjusters need the terms in force on the loss date, and wrong terms are a known cause of misadjudicated claims
- Why this specific skill: The exclusive end date, the other-line rule, and the no-answer cases for overlap and conflict are written only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know that overlaps and conflicts get no terms, or the exact line wording, and a general agent would pick the latest version

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the version and terms per claim, as the prompt asks. The expected lines are computed from the case's CSVs by a solver in coverage.py and timeline.py, not pasted. The line forms, the dollar and percent formatting and the order of conflicting terms are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; each line is compared in full, so a wrong version, a wrong term or an overlap answered with a chosen version is rejected
- Corner cases: The comparison ignores case (check_answer lowercases both sides), which the skill does not say, so "no Coverage" would pass. Whitespace runs are collapsed. The solver's validation raises on bad data (for example an end date not after its start), which would break the verifier rather than a run; otherwise none found

Feedback from human on verifiers:

TBA
