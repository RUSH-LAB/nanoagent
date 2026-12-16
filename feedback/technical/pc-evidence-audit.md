# [ ] pc-evidence-audit

**Decision: Technical. Checking that facts an AI pulled from documents are really backed by the page it cites is a real need, but it is quality control for teams that automate document processing. As written the pages are invented key=value lines and the check is exact string matching with the author's own outcome labels; a good version would use real pages (a lease, a policy, a lab report) and have the agent judge whether each extracted fact is stated on the page it cites, reading amounts and dates as written there**

Author: Zihe Liu (ZiheLiu0424)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, document extraction

Difficulty: TBA
  - Reason: TBA

Skill summary: It audits facts that an extraction model pulled out of document pages by checking each fact's quoted evidence against the actual page text, and records whether each one holds up

Background (non-technical general description): Companies use AI models to extract facts, such as dates and amounts, from documents like leases and contracts. Before anyone relies on those facts, a careful reviewer checks that each one is supported by an exact quote from the source page. This is a quality-control step for teams that automate document processing

## [ ] Task prompt

- Example: Our extraction model pulled fields out of the policy-2026-0441 policy pack. The page text and the model's output are attached. Can you audit every fact against the exact source line it quotes and save the results as audit.csv?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this pipeline's own extracted.jsonl and page files and uses its own outcome names and line rules
    - Why bundle: Anyone who checks an extraction model's output against its sources can use it, and it can work together with other document skills
- Unique and specific to the task prompt: No
  - Reason: It works for any extraction audit with pages and quoted evidence lines
- Reasonable: Yes
  - Reason: Teams that automate document processing do need to check that extracted facts are backed by the page they cite, but it is their quality-control step, not an everyday need
- Why this specific skill: The nine outcomes, their order and what counts as a field line are defined only in the skill
- Could other common skills do it: No
  - Reason: Other skills cannot know the outcome names, their priority or the field-line rule, and the run has no other source for them

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every fact's outcome in audit.csv, as the prompt asks. The expected file is computed by the audit rules in audit.py from the case's pages and extracted.jsonl, not pasted. The header, the row order and the outcome names are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; every row is compared, so one wrong outcome, a missing fact or a wrong order is rejected
- Corner cases: Spaces around cells and blank lines are ignored, which the skill does not allow or forbid. The file is read from workspace/audit.csv. Pages with carriage returns or unusual line breaks are split by splitlines as the skill says; otherwise none found

Feedback from human on verifiers:

TBA
