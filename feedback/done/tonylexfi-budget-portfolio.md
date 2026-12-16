# [ ] tonylexfi-budget-portfolio

Author: tonylexfi
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, data vendor selection

Difficulty: Medium
  - Reason: Every combination must be checked against four limits at once (budget, number of contracts, legal approval, every kind of data covered); the traps are that the top-rated vendors one by one do not give the best set, a high-rated vendor without legal approval, the tie rules (lower cost, then names), and a case where nothing fits

Skill summary: A team buying yearly data subscriptions has a shortlist of vendors, each with a cost, the rating the team gave it after the demos, the kinds of data it covers and whether legal has approved it; it picks the combination with the highest total rating that fits the budget and the most contracts allowed, uses only approved vendors and covers every kind of data needed; for example, an online shop needing payments, web traffic and returns data with $7,500 and at most 3 vendors gets Crumb Data, Ledgerline and Tally Point ($7,000, rated 16), because the better-rated web traffic vendor would break the budget

Background (non-technical general description): Organizations that depend on outside data, such as data analytics teams, buy it from commercial data vendors under a limited budget. Before purchase, the company's legal team has to approve each vendor's license, and the team scores each vendor. Whoever manages procurement must choose the best combination of vendors that still covers every kind of data needed

## [ ] Task prompt

- Example: I'm trying to close out the data feeds for our supply chain dashboard and could use a second pair of eyes. We need demand, labor and freight covered, the budget is $10,000 a year, and procurement won't let us take on more than 3 vendors. Here's where the team landed after the demos. Northwind Demand Signals is $6,000 a year, covers demand and labor, and scored 10. Pallet Analytics is freight only, $4,000, scored 7. Harbor & Rail Data covers demand and freight for $5,000 and scored 9. WageWatch is labor only at $3,000 and scored 5. Basket Insights does demand for $2,000 and scored 4. FreightPulse was the standout, labor and freight for just $1,000 and a score of 20, but legal still hasn't signed off on their license. CrewMetrics covers labor and freight for $4,000 and scored 7. Who should we sign with?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the team's own selection rules: legal approval is needed, the score decides, then lower cost, and the shortlist is a procurement export with set columns
    - Why bundle: Anyone buying data or services under a budget can use it, and it can work together with other procurement skills
- Unique and specific to the task prompt: No
  - Reason: It works for any vendor shortlist, budget and limit
- Reasonable: Yes
  - Reason: Teams do have to pick vendors under a budget and a contract limit
- Why this specific skill: The tie-break order and the legal approval filter are the team's own choices
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the best set, cost and score the prompt asks for. The expected set is computed by an exhaustive search (rules.py:expected) from the vendors in the CSV or typed into the verifier from the prompt, with the budget, limit and needs typed by hand. The three lines are stated in the skill
- Too vague, what it would miss: Not too vague; it compares the vendor list, cost and score exactly
- Corner cases: Vendors are sorted by code point (rules.py:5), so upper case sorts before lower case, while the skill says alphabetical. The Cost line accepts $ and commas (vendors.py:35), which the skill does not allow, so that is too lenient. The none answer is never tested in the cases

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: yes, with the conflict resolved by keeping the staff deletion of tasks/catalog-every-source (its files from the PR were removed); benchmark/config.yaml and run.py keep both openai/gpt-oss-120b and the PR's qwen/qwen3.7-flash, and harnesses/claude-onepass and reports/am555/, reports/fs72/ are in. Checks on the merged result: uv run ruff check . passes; ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task), and check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json added (006, 007 and 009 attach a vendor CSV; 008 and 010 give the vendors in the prompt), verifiers/verifier_006-010.py added, each computing EXPECTED with the existing vendors.answer from the CSV or the vendors typed from the prompt (budget, limit and needs typed by hand). Expected answers: 006 none (Cost 0, Score 0), 007 three vendors, 008 one vendor (MarineGrid), 009 four vendors ($40,000), 010 three vendors. Skill, rules.py and vendors.py unchanged
- Review points it touches: Verifier, Corner cases: the review notes the none answer is never tested; case 006's expected answer is none. The sort by code point and the Cost line accepting $ and commas are unchanged. Task prompt: five more prompts, two with the vendors in the text and three with an attached tracker export
- Your update:

### PR #77 (tonylexfi, am555): tonylexfi tasks: use cases 006–010 for five tasks (am555)

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py): no set within a two-vendor limit, a blank legal approval, a score tie broken by cost, one vendor beating every combination, a set spending exactly the budget, an alphabetical tie won by the longer set; skill and solver unchanged
- Review points it touches: Task prompt: five more examples (flu-season dashboard, CMO attribution model, vessel data told in words, energy desk export, a lowercase retail note). Verifier: the new verifiers use the existing rules.py/vendors.py; the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases. Corner cases: the review noted the none answer is never tested; the PR says 006 has no set within a two-vendor limit. Difficulty (Medium): PR reports Codex 10/10 right, 4.0 mean tool calls
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: the skill, rules.py and vendors.py are unchanged, and the PRs only added cases 006-010 |
| Task prompt | Natural, e.g. 001 (supply chain dashboard, vendors in the text) | Still natural, e.g. 006: "We're trying to lock in the data for the flu season dashboard before the steering committee meets...". Each new prompt gives the budget, limit and needs in plain words, and 006, 007 and 009 attach a tracker export with extra columns (Owner, Notes, Contract term) |
| Skills | Both custom and bundle; it states legal approval, budget, limit, coverage, then score, cost and names | Unchanged (`git diff 5e473e8e4 HEAD` touches no skill file) |
| Verifier | Exhaustive search in rules.py:expected from the case's vendors; budget, limit and needs typed by hand | Same for 006-010: the vendors come from the CSV (006, 007, 009) or are typed from the prompt (008, 010, which match the prompts), and the answer is computed by rules.py. It checks no rule the skill leaves out |
| Use cases | 001-005 | 001-010. Each new case tests something different. 006 is none, and would not be if pending vendors counted (CityPulse + RxStream) or the limit were 3. 007 has a blank legal cell (Funnelworks) and a score tie at 20 that the lower cost settles ($11,500 vs $11,900). 008 is one vendor (MarineGrid, 16) against the best three-vendor set (15). 009 spends the budget exactly ($40,000, 16 vendors, limit 4). 010 has a score and cost tie (16, $10,000) that the alphabetical rule settles: Atlas+Mosaic+Quill beats Atlas+Zephyr. The data is realistic and not from a template. Weak: in 010 the unapproved Orbit Spend Panel changes nothing (with it approved the answer is the same), and in 008 everything is approved and the limit is not binding |
| Difficulty | Medium | Still Medium. The PR reports Codex 10/10 right; the new cases are no harder in kind than 001-005 |

- Open points from the staff review:
  - The "none answer is never tested" note was already wrong for the old version: 003's expected answer is `Vendors: none` (GlobalScan is unapproved and four regions need four vendors with a limit of 3). Now 006 tests none as well.
  - Sorting by code point (rules.py:5, `key=lambda row: row.id`) instead of alphabetically: still open. No case has a name where the two orders differ, so no answer changes.
  - The Cost line accepts `$` and commas (vendors.py:35): still open, and still more lenient than the skill's "whole number".
- New problems: none that make an answer wrong. In 010 the legal rule has no effect (Orbit Spend Panel approved or not gives the same answer), so that case tests only the tie rule.
- **Suggested decision: done** — The PRs add five distinct, realistic cases. Their verifiers are computed by the unchanged solver from each case's own data. Every expected answer was recomputed and matches, and `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem.
