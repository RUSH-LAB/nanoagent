# [ ] uc-g28-expense-audit

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (apply an organization's real travel rules), here auditing a whole travel expense claim under the University of California's G-28 (duplicates, personal lines, missing receipts, lodging and meal caps); the same author's uc-g28-flight-policy is already in this group, and the merged task can include the claim audit. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, travel expense audit

Difficulty: TBA
  - Reason: TBA

Skill summary: It audits a University of California travel expense report against the department's travel rules, listing every line that is not paid in full with the reason and the corrected total

Background (non-technical general description): The University of California is a large public university system, and its employees are reimbursed for business travel under a policy called Business and Finance Bulletin G-28, Travel Regulations. A department's finance staff audit each travel expense claim against these rules and reduce or refuse lines that don't comply. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Can you audit this travel report against G-28 for me? It's Dr. Priya Raman's trip to the entomology meeting in San Diego, export attached. She left Monday September 14 at 6:30 am and got back Wednesday September 16 at 9:10 pm. The combined federal per diem for San Diego is $275 a day, if that matters. Her note on the report:

  "Hi! Receipts attached for everything that matters. The sushi at the airport on the last night came to $66.01. I know that nudges the day a hair over, but San Diego's federal per diem is way above $92 and I stayed well under the hotel cap, so it should net out. The bell desk and shuttle tips are just tips, not meals. Thanks! Priya"

  Which lines don't get paid in full, and what's the corrected total?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the department's own G-28 audit rules and the export's columns
    - Why bundle: Anyone who audits travel claims at the University of California can use it, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any UC travel expense report
- Reasonable: Yes
  - Reason: Departments do audit travel claims before they are paid
- Why this specific skill: The audit rules are the department's own paraphrase, with its own clarifications
- Could other common skills do it: No
  - Reason: Without the skill the agent has no source for the caps, receipt limits and order of checks, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the lines not paid in full, their reasons and the corrected total, as the prompt asks. The expected lines are computed from the case's CSV by audit_lines in rules.py, with the trip times and per diem typed in from the prompt. The line format and the reason labels are in the skill
- Too vague, what it would miss: Not too vague; it compares every flagged line, its reason and amount, and the total exactly
- Corner cases: In the long-term case the room paid for a night is derived from the line's amount minus taxes divided by nights (rules.py:114), not the Nightly Rate column; this matches the data because every Amount equals nights times rate plus taxes. Case 004 is 43199 minutes, so it is under 30 days and the standard rules apply, which the skill states

Feedback from human on verifiers:

TBA
