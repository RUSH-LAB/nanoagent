# [ ] vc-query-evaluator

**Decision: Mergeable into vc-report-generator, which is being revised. Tracking YC startups is a real investor need, but this version is a basic filter on an attached export of YC's public directory; in the merged task finding a company's peers (same batch, city or industry) is one step of the screening memo, with the agent looking companies up itself. The author gets credit**

Author: as620-rgb
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, startup directory

Difficulty: TBA
  - Reason: TBA

Skill summary: It finds the Y Combinator companies in a list that share a batch, location or industry with a given company, optionally narrowed to one industry

Background (non-technical general description): Y Combinator (YC) is a well-known US startup accelerator, and it publishes a public directory of the companies it has funded, with their batch, location and industry tags. Investors and founders often want to find a company's peers, meaning other companies that started in the same period, sit in the same place or work in the same field. The task asks for those peers from a company list

## [ ] Task prompt

- Example: I'm putting together a slide on Instacart's YC cohort. Using the YC company export I've attached, which other companies went through the same batch?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the YC export's columns, where industries are separated by semicolons
    - Why bundle: Anyone with a list of companies can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any peer question on a YC company list, not just this company
- Reasonable: Yes
  - Reason: Analysts build comp sets and cohort slides from lists like this all the time
- Why this specific skill: It says what counts as a peer and what is listed as shared for each relation, so every answer has the same shape
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the peers, what each shares and the total. The expected lines are computed by peers() in peers.py from the case's CSV, and the line format matches the skill's Output format
- Too vague, what it would miss: Not too vague; the set of peers, each shared value and the total must be exact
- Corner cases: Peer order and the order of shared values do not matter (peers.py:normal sorts them), which the skill does not require either; the name must match case exactly; none found otherwise

Feedback from human on verifiers:

TBA
