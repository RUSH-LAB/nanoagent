# [ ] vc-yc-extractor

**Decision: Mergeable into vc-report-generator, which is being revised. Tracking YC startups is a real investor need, but this version reads a saved copy of YC's public directory page; in the merged task pulling the companies of an industry and batch years is one step of the screening memo, with the agent using YC's directory itself. The author gets credit**

Author: as620-rgb
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, startup directory

Difficulty: TBA
  - Reason: TBA

Skill summary: It reads a saved Y Combinator directory web page and lists the companies that match a chosen industry, batch season and range of batch years

Background (non-technical general description): Y Combinator (YC) is a well-known US startup accelerator that publishes a public Startup Directory listing its companies by batch, industry and location. Investors and researchers sometimes save that web page and want a filtered list, for example the companies from certain years in one industry. The task works from the saved page rather than the live site

## [ ] Task prompt

- Example: I saved the YC company directory page in my browser, it's attached. Which of the companies on it are fintech companies?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the layout of the saved YC directory page, where the batch, industry and sub-industry tags come in a set order
    - Why bundle: Anyone who saves a directory page can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any industry, season and year range on the saved page
- Reasonable: Yes
  - Reason: A person working from a saved page needs the matching companies without reading hundreds of cards
- Why this specific skill: It says which tag is the industry and how seasons and year ranges match, which the page does not say
- Could other common skills do it: No
  - Reason: Without the skill the agent has to guess which tag is the industry and whether a sub-industry counts, and the page is a large HTML file with no stated structure

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the exact list of matching names. The expected names are parsed from the saved HTML by directory.py (the student's reader) and filtered by keeps() in extract.py, and the format matches the skill's Output format
- Too vague, what it would miss: Not too vague; the list of names must be exactly the matching set, so a missed company or an added sub-industry match is rejected
- Corner cases: Names and order are compared ignoring case and order (extract.py:check), so a wrongly cased name is accepted; HTML entities are unescaped in the expected names; none found otherwise

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #49 (as620-rgb, as620 and yh207): Add use cases 006-010 to the ten tasks of as620 and yh207
- Merged: no: the PR's contact-deduplicator cases 006-010 were written against the student's solver from before the staff rebuild (commits 020d2087e, f5389ceca: phone numbers compared with libphonenumber in E.164, read in the person's country). Their verifiers call contacts.expected(case, file[, columns]) without a region, and the PR states its case 009 expects phones with and without +1 not to match, the rule the staff fix replaced. On the merged branch `./run.sh check` with cases widened to 001-010 fails on contact-deduplicator 006-010 (verifier_010.py: AttributeError: 'tuple' object has no attribute 'upper' in phonenumbers.parse; 006-009 fail to load). The PR is merged whole or not at all. The other nine tasks' cases pass the stock check (only the expected 001-005 line) and the widened check.
- What changed: added use cases 006-010 (filters on the saved YC directory page: real estate and construction, education in a winter batch, B2B in W2012-W2013, consumer in W2016-W2017, healthcare summer batches 2017-2020; verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged.
- Review points it touches:
  - Decision (mergeable into vc-report-generator): not addressed; the task stays separate and still works from a saved directory page.
- Your update:

### PR #50 (as620-rgb, as620 and yh207): pi-sketch and pi-sketch-v2: pi with a streaming file profile (reservoir sampling, KMV, Count-Min), and our report
- Merged: no: the PR is stacked on #49 and carries its commit f792c8cce (the same cases 006-010), so merging it brings in #49's contact-deduplicator cases, which fail against the staff-rebuilt solver (widened `./run.sh check task=contact-deduplicator` on the merged branch: cases 006-010 fail to load). Its own commits add harnesses/pi-sketch, harnesses/pi-sketch-v2 and reports/as620/ and change no task.
- What changed: for this task, the same use cases 006-010 as PR #49 (no other change).
- Review points it touches: as for PR #49 above.
- Your update:
