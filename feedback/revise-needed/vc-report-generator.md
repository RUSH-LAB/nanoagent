# [ ] vc-report-generator

**Decision: Revise. Tracking and screening YC startups is a real investor need, and this is the base for the vc- group (vc-query-evaluator, vc-yc-extractor, vc-data-normalizer and vc-graph-builder merge into it). As written the YC directory is attached as an export, competitors are companies with the same second industry tag, and the risk score is an invented rubric; the agent should look the company up itself on YC's public directory and the web, judge competitors by what the companies actually do, and apply screening criteria stated the way a fund states them, writing the screening memo for the partner meeting**

Author: as620-rgb
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, venture screening

Difficulty: TBA
  - Reason: TBA

Skill summary: It works out the facts for a fund's screening memo on a Y Combinator company, namely its industry, its competitors in the directory, a risk score and a recommendation as of a given year

Background (non-technical general description): Y Combinator (YC) is a well-known US startup accelerator that publishes a directory of the companies it has funded. Venture capital funds write short screening memos on companies they are considering, covering competitors, risk and a recommendation. The rules are summarized in the skill
## [ ] Task prompt

- Example: I'm drafting the screening memo on Amplitude for Monday's partner meeting. The YC directory export is attached. Who does it compete with in there, and what risk score and recommendation does our rubric give it for 2026?
- Natural or too structured: Too structured
  - Reason: Every prompt attaches an export of YC's public directory, and the competitors and risk score follow the author's own rules rather than how a fund judges them

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It applies the fund's own risk rubric and its own definition of a competitor to the YC export
    - Why bundle: Any analyst writing a screening memo can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any company in the export and any year
- Reasonable: Yes
  - Reason: Analysts need the competitors, score and call for a screening memo
- Why this specific skill: The rubric's points, caps and thresholds are the fund's own
- Could other common skills do it: No
  - Reason: Other skills cannot know the fund's rubric, which exists only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the competitors, risk score and recommendation. The expected values are computed from the export by competitors() and rules.score in memo.py, and the three lines are the ones in the skill's Output format
- Too vague, what it would miss: Not too vague; the competitor set, the score to two decimals and the recommendation all must match
- Corner cases: Competitors are split on commas and compared as a set ignoring case (memo.py:fields), so a blank Competitors line is accepted as "none" and a company named "None" would be dropped; no company name in the export has a comma, so none found in the data

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #49 (as620-rgb, as620 and yh207): Add use cases 006-010 to the ten tasks of as620 and yh207
- Merged: no: the PR's contact-deduplicator cases 006-010 were written against the student's solver from before the staff rebuild (commits 020d2087e, f5389ceca: phone numbers compared with libphonenumber in E.164, read in the person's country). Their verifiers call contacts.expected(case, file[, columns]) without a region, and the PR states its case 009 expects phones with and without +1 not to match, the rule the staff fix replaced. On the merged branch `./run.sh check` with cases widened to 001-010 fails on contact-deduplicator 006-010 (verifier_010.py: AttributeError: 'tuple' object has no attribute 'upper' in phonenumbers.parse; 006-009 fail to load). The PR is merged whole or not at all. The other nine tasks' cases pass the stock check (only the expected 001-005 line) and the widened check.
- What changed: added use cases 006-010 (screens of Algolia 2017, Lucira Health 2015, Clipboard 2026, Embark Trucks 2019, Heap 2015 from the attached YC directory export; verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged.
- Review points it touches:
  - Decision (revise: look the company up on YC's public directory and the web, judge competitors by what companies do, fund-style criteria): not addressed; the new cases keep the attached export, the second-industry-tag competitor rule and the risk-score rubric.
- Your update:

### PR #50 (as620-rgb, as620 and yh207): pi-sketch and pi-sketch-v2: pi with a streaming file profile (reservoir sampling, KMV, Count-Min), and our report
- Merged: no: the PR is stacked on #49 and carries its commit f792c8cce (the same cases 006-010), so merging it brings in #49's contact-deduplicator cases, which fail against the staff-rebuilt solver (widened `./run.sh check task=contact-deduplicator` on the merged branch: cases 006-010 fail to load). Its own commits add harnesses/pi-sketch, harnesses/pi-sketch-v2 and reports/as620/ and change no task.
- What changed: for this task, the same use cases 006-010 as PR #49 (no other change).
- Review points it touches: as for PR #49 above.
- Your update:
