# [ ] parcel-postage

**Decision: Revise. The need is real (what each box will cost to mail at the post-office counter), but a shop owner would not copy USPS's price table into a spreadsheet and download the zone chart for their ZIP before asking, so the prompts are too technical. Have the person give only the boxes (order, ship-to ZIP, weight, size) and the agent look up USPS's current Ground Advantage retail prices, fees and zone chart itself; keep the traps (the zone and its ZIP exceptions, charging big light boxes by size, the long and bulky box fees, too heavy and too large). Prices change each January and July, so the checker's saved copy must be refreshed or pinned to a dated price list**

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, parcel postage

Difficulty: TBA
  - Reason: TBA

Skill summary: It works out the USPS Ground Advantage retail postage for each parcel from a shipping origin using the price table and zone chart, or explains why a parcel cannot be priced

Background (non-technical general description): USPS Ground Advantage is the United States Postal Service's standard ground shipping service for parcels. Its retail price depends on the parcel's weight, size and the shipping zone, a distance band between the sending and receiving ZIP codes. Small online sellers and anyone sending many parcels need to work out the postage for each one

## [ ] Task prompt

- Example: I'm shipping today's orders from our shop in Houston (77005) by USPS Ground Advantage at the post office counter. I've attached the orders, USPS's Ground Advantage retail price table, which I copied into a spreadsheet, and the zone chart for our ZIP. What will postage come to for each box?
- Natural or too structured: Too structured
  - Reason: A shop owner would not copy USPS's price table into a spreadsheet and download the zone chart for their ZIP before asking

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on USPS's own price table and zone chart formats and the Ground Advantage rules
    - Why bundle: Anyone who ships parcels by Ground Advantage can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any parcels from any origin ZIP
- Reasonable: No
  - Reason: The need is real, but the USPS price table and zone chart attached to it are not what a shop owner would have
- Why this specific skill: The order of the checks, dimensional weight, fees and zone exceptions are defined only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent has no source for these rules, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the postage or status per parcel that the prompt asks for. The expected lines are computed by line() in verifiers/postage.py from each case's prices.csv and zone_chart.csv, with the parcels typed in from the orders or prompt. Every status word and the order name are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every parcel's amount or status in order
- Corner cases: It accepts $23.8 for 23.80 (same() compares the numbers), though the skill says two decimals and no $; a weight like .5 is invalid_parcel because the number needs a digit before the point

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #111 (aw153-rice, zf28): PI-Repl Task and Test Case Additions (aw153 and zf28)
- Merged: no: the PR breaks README.md's rule that starting files and prompts are real or realistic, never filler made for the task, and fixing it would mean rewriting the student's work: citation-field-mismatch's files/006/references.txt holds '2. Nobody AB. A paper that was never published anywhere. Not A Journal. 1999;1(1):1-2. doi:10.1234/comp580-not-a-real-paper' (it names the course), pubmed-full-text-available 006 asks about 'PMID 99999999, PMID 1234567 … One of those numbers may be a typo', and refill-too-soon's cases are 2-5 row logs each built for one rule with a sentence pointing at it. citation-field-mismatch is also the job of citations-not-on-pubmed (same author, the same DOI/ecitmatch lookup). The PR is decided whole, so this task's changes are not merged either. The code checks pass: ./run.sh check, in an uncommitted trial merge, fails only on "use-cases/ must hold exactly 001.json ... 005.json" and check with its case list widened to 001-010 in memory passes every check for each of the PR's tasks; uv run ruff check . passes
- What changed: verifiers/postage.py gains orders(); verifier_001/003/005 now read parcels from the case's orders.csv instead of typed-in values (answers unchanged); use-cases/006-010.json with files/ (Etsy, order-system and eBay exports, prices.csv, zone_chart.csv) and verifiers/verifier_006-010.py added. 006 Etsy orders from Portland, Maine; 007 APO care packages; 008 an export with one row per failure (too heavy, a bad ZIP '8O205', invalid parcel, too large, no zone); 009 four trade-show boxes; 010 an eBay export with added weight and size
- Review points it touches: Verifier: 001, 003 and 005 now compute from their files, as README asks. Task prompt: five more prompts; 008's export reads as one row per failure class; etsy_orders.csv carries weight and dimensions, which Etsy exports do not
- Your update:
