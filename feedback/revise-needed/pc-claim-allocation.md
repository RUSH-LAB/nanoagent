# [ ] pc-claim-allocation

**Decision: Revise. The situation is real, but splitting one claim is basic insurance arithmetic any model knows, and the allowed amounts come from the insurer's Explanation of Benefits, which already lists what the patient owes. Make it the patient's real question, whether the hospital's bill matches what they owe, across several claims in a year with the plan's yearly out-of-pocket maximum, instead of the insurer's per-claim cap, which health plans rarely have. pc-coverage-timeline (which terms applied on the date of loss) merges into it as the first step, see [mergeable/pc-coverage-timeline.md](../mergeable/pc-coverage-timeline.md)**

Author: Zihe Liu (ZiheLiu0424)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, insurance claims

Difficulty: TBA
  - Reason: TBA

Skill summary: It splits the allowed cost of a health or auto insurance claim between the insurer and the patient after applying the deductible, the coinsurance share and the insurer's cap per claim

Background (non-technical general description): When someone makes an insurance claim for medical care or car repairs, the cost is shared between the insurer and the policyholder through terms such as a deductible (the first amount the policyholder pays), coinsurance (a percentage split afterwards) and a cap on what the insurer pays. Claims staff and billing teams work out each side's share. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Got the hospital's itemized statement for my ER visit (claim 88-4471), it's attached. My deductible is $1,500 and I'd already met $1,150 of it this year, then 20% coinsurance, and the plan pays at most $5,000 for an ER visit. The hospital billed way more than the allowed amounts. How much does the insurer pay and how much do I owe?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows this plan's own allocation steps: billed amounts ignored, auto deductible per event, cap applied to the insurer's share, whole cents with half cents rounded up
    - Why bundle: Anyone who explains a claim bill (patient, adjuster, billing office) can use it, and it can work together with other insurance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any health or auto claim split from allowed amounts, not just these claims
- Reasonable: No
  - Reason: The situation is real, but splitting one claim is basic arithmetic, and the insurer's Explanation of Benefits already gives the answer
- Why this specific skill: The order of deductible, coinsurance and cap, and the auto and rounding rules, are written only in the skill
- Could other common skills do it: No
  - Reason: Plans differ on these steps, and the run has no source for this one's rules and the answer line format except the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the insurer and patient amounts the prompt asks for. The expected amounts are computed by a Decimal solver in claims.py from the case's lines (CSV, or the rows its PDF was printed from) and the terms the prompt states, not pasted. The line format and two-decimal dollars are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; every claim line is compared exactly, so a wrong cent, a swapped share or a missing claim is rejected
- Corner cases: Spaces inside a line are normalized, but "$1,234.56" or a thousands comma is rejected, as the skill says. Terms are typed into each verifier file, so an agent that reads a term differently from the prompt is judged against the typed one. The half cent case (case 004) is handled with ROUND_HALF_UP; otherwise none found

Feedback from human on verifiers:

TBA
