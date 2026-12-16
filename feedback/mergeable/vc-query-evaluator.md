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

## Updates from student PRs

### PR #49 (as620-rgb, as620 and yh207): Add use cases 006-010 to the ten tasks of as620 and yh207
- Merged: no: the PR's contact-deduplicator cases 006-010 were written against the student's solver from before the staff rebuild (commits 020d2087e, f5389ceca: phone numbers compared with libphonenumber in E.164, read in the person's country). Their verifiers call contacts.expected(case, file[, columns]) without a region, and the PR states its case 009 expects phones with and without +1 not to match, the rule the staff fix replaced. On the merged branch `./run.sh check` with cases widened to 001-010 fails on contact-deduplicator 006-010 (verifier_010.py: AttributeError: 'tuple' object has no attribute 'upper' in phonenumbers.parse; 006-009 fail to load). The PR is merged whole or not at all. The other nine tasks' cases pass the stock check (only the expected 001-005 line) and the widened check.
- What changed: added use cases 006-010 (same-location and same-industry questions on the YC export: Lucira Health's location, Checkr's batchmates tagged Industrials, Algolia, Coinbase, Benchling; 006 answers Total: 0 since Emeryville is not San Francisco; verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged.
- Review points it touches:
  - Decision (mergeable into vc-report-generator): not addressed; the task stays separate.
- Your update:

### PR #50 (as620-rgb, as620 and yh207): pi-sketch and pi-sketch-v2: pi with a streaming file profile (reservoir sampling, KMV, Count-Min), and our report
- Merged: no: the PR is stacked on #49 and carries its commit f792c8cce (the same cases 006-010), so merging it brings in #49's contact-deduplicator cases, which fail against the staff-rebuilt solver (widened `./run.sh check task=contact-deduplicator` on the merged branch: cases 006-010 fail to load). Its own commits add harnesses/pi-sketch, harnesses/pi-sketch-v2 and reports/as620/ and change no task.
- What changed: for this task, the same use cases 006-010 as PR #49 (no other change).
- Review points it touches: as for PR #49 above.
- Your update:
