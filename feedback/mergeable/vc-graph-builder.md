# [ ] vc-graph-builder

**Decision: Mergeable into vc-report-generator, which is being revised. Tracking YC startups is a real investor need, but this version is developer data loading with an invented competitor rule (the same second industry tag); in the merged task relating companies (batch, city, industry, competitors judged by what they do) is one step of the screening memo. The author gets credit**

Author: as620-rgb
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, startup knowledge graph

Difficulty: TBA
  - Reason: TBA

Skill summary: An investment analyst names some Y Combinator companies and attaches YC's company list; for each company it writes one line per fact to load into a graph tool (which YC batch it was in, its city, each of its industry tags) and a "competes with" line for every two named companies that share the same second industry tag; for example, Airbnb gets "Airbnb | IN_BATCH | Winter 2009", "Airbnb | LOCATED_IN | San Francisco, CA, USA" and one line each for Consumer and Travel, Leisure and Tourism, and Heap, Segment and Amplitude, all tagged B2B then Analytics, give Heap competes with Segment, Heap with Amplitude and Segment with Amplitude

Background (non-technical general description): Y Combinator (YC) is a well-known US startup accelerator, and it publishes a public directory of the companies it has funded, with their batch, location and industry tags. An investment fund's analysts may turn such a directory into a knowledge graph, a web of linked facts, to see which companies are related. The rules are summarized in the skill
## [ ] Task prompt

- Example: I'm loading part of our YC watchlist into a graph tool. For DoorDash, Instacart, Benchling, Amplitude and Segment, give me the edge list from the attached YC export: batches, locations, industries and who competes with whom.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The relation names, the sub-industry competition rule and the YC export columns are the fund's own graph format
    - Why bundle: Any analyst loading a watchlist into a graph tool can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of companies from the YC export, not just these five
- Reasonable: Yes
  - Reason: Part of a real investor need (tracking YC startups), merged into vc-report-generator
- Why this specific skill: The fund decides what counts as competition (the same second tag) and how each edge is named
- Could other common skills do it: No
  - Reason: Other skills cannot know the relation names or that competition means a shared sub-industry, and they are only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the whole edge list. The expected edges are computed by graph() in rules.py from the export in use-cases/files/001/companies.csv for the companies the prompt names, and the line format is the one in the skill's Output format
- Too vague, what it would miss: Not too vague; it needs exactly the same set of edges, so a missing industry, a wrong location or a wrongly written competition edge is rejected
- Corner cases: kgraph.py:check sorts the edges before comparing, so edges in the wrong order are accepted though the skill says companies go in the analyst's order, and names in the wrong case are accepted (casefold); otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #49 (as620-rgb, as620 and yh207): Add use cases 006-010 to the ten tasks of as620 and yh207
- Merged: no: the PR's contact-deduplicator cases 006-010 were written against the student's solver from before the staff rebuild (commits 020d2087e, f5389ceca: phone numbers compared with libphonenumber in E.164, read in the person's country). Their verifiers call contacts.expected(case, file[, columns]) without a region, and the PR states its case 009 expects phones with and without +1 not to match, the rule the staff fix replaced. On the merged branch `./run.sh check` with cases widened to 001-010 fails on contact-deduplicator 006-010 (verifier_010.py: AttributeError: 'tuple' object has no attribute 'upper' in phonenumbers.parse; 006-009 fail to load). The PR is merged whole or not at all. The other nine tasks' cases pass the stock check (only the expected 001-005 line) and the widened check.
- What changed: added use cases 006-010 (edge lists for given company lists from the attached YC export: media/storage, two overlapping partner lists, companies outside the Bay Area, seven B2B companies, five hard-tech companies; verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged.
- Review points it touches:
  - Decision (mergeable into vc-report-generator): not addressed; the task stays separate.
- Your update:

### PR #50 (as620-rgb, as620 and yh207): pi-sketch and pi-sketch-v2: pi with a streaming file profile (reservoir sampling, KMV, Count-Min), and our report
- Merged: no: the PR is stacked on #49 and carries its commit f792c8cce (the same cases 006-010), so merging it brings in #49's contact-deduplicator cases, which fail against the staff-rebuilt solver (widened `./run.sh check task=contact-deduplicator` on the merged branch: cases 006-010 fail to load). Its own commits add harnesses/pi-sketch, harnesses/pi-sketch-v2 and reports/as620/ and change no task.
- What changed: for this task, the same use cases 006-010 as PR #49 (no other change).
- Review points it touches: as for PR #49 above.
- Your update:
