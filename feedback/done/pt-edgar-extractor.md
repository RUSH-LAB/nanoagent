# [ ] pt-edgar-extractor

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, financial filings

Difficulty: Easy
  - Reason: Three numbers read off real statements; the traps are the units (thousands or millions), losses written in parentheses, columns that run oldest or newest first, the three-month column of a quarterly report rather than year to date, the company's own share of net income, and a missing balance sheet giving none

Skill summary: An investor or analyst has the financial statements from a company's annual or quarterly report (its 10-K or 10-Q filed with the SEC) and wants three numbers for their spreadsheet: total revenue, net income and total assets, for the latest period, in plain dollars; it reads the right line and column of each statement and converts the units; for example, Chipotle's 2025 report shows "Total revenue 11,925,601" in thousands, which is $11,925,601,000

Background (non-technical general description): Companies listed in the US file annual (10-K) and quarterly (10-Q) reports with the SEC, the securities regulator, which are published on its EDGAR database. Their financial statements report figures such as revenue, net income and total assets, which analysts copy into their own models

## [ ] Task prompt

- Example: Can you grab revenue, net income and total assets from the attached Chipotle 10-K pages? I need them in plain dollars for my model.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who pulls figures out of 10-K or 10-Q pages can use it, and it can work together with other skills such as a comps sheet or a model builder
- Unique and specific to the task prompt: No
  - Reason: It works for any 10-K or 10-Q statement pages, not just this company
- Reasonable: Yes
  - Reason: Analysts often copy these three figures into a model and mix up units, signs and columns
- Why this specific skill: It fixes which line, which column and which unit to read, for example the company's share of net income and the three-month column of a 10-Q
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It asks for exactly the three figures the prompts ask for, the expected lines are parsed from each case's own file by filings.py (units, parentheses, column choice), and the whole-dollar, no-comma and none rules are all in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all three lines exactly, so a wrong column, wrong unit, wrong sign or the noncontrolling figure fails
- Corner cases: None found in the five files; filings.py picks the latest year by the header and the three-month column of the 10-Q, and a missing balance sheet gives none (Netflix). The parser reads a dash value as 0 (filings.py amount), which the skill does not say, but none of the targeted lines is a dash

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Filing extracts: 006 Harbor 10-Q (latest quarter), 007 Pine Vale annual filing cut off early, 008 Mayridge 10-K starting with the balance sheet, 009 Alder Ridge half-year filing (Q2), 010 North Pier 10-K
- Review points it touches: Verifier, Corner cases: more filing layouts (a truncated filing, the balance sheet first, a half-year filing) go through filings.py; the dash-as-0 parsing the review notes is unchanged. Task prompt: five more prompts
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (box not ticked) | Weakened: skill, filings.py and 001-005 are unchanged, but 006-010 are hand-made toy filings of companies that do not exist, and 010 makes the unstated dash-as-0 rule decide its answer. |
| Task prompt | Natural: "Can you grab revenue, net income and total assets from the attached Chipotle 10-K pages? I need them in plain dollars for my model." | Mixed: 006 "Could you fill in our revenue, earnings and asset fields from Harbor's September 10-Q?" is natural, but 007 ("My copy ... cuts off early"), 008 ("The Mayridge 10-K extract starts with the balance sheet") and 009 ("half-year filing ... I need Q2") narrate the trap the file holds, sentences that exist only to make the case work. |
| Skills | extract-fields: total revenue, company's share of net income, total assets; latest column, three-month column of a 10-Q; units, parentheses, `none` for a missing statement | Unchanged. |
| Verifier | filings.py parses each case's own file; dash read as 0 not stated in the skill, but no targeted line was a dash | Still computed by code from each case's file (verifier_006-010.py call `answer(<file>)`): 006 67121000 / 4301000 / 181452000; 007 871000000 / -3000000 / none; 008 940105 / -43350 / 9092003; 009 37821000 / 1410000 / 316000000; 010 799000000 / 0 / 559000000. 010's net income comes from a `—` (files/010/north_pier.txt:13, filings.py:51-52), a rule the skill does not state. |
| Use cases | 001-005: real EDGAR filings (Chipotle, Snap, Netflix, Uber, Ford) | 001-010. 006-010 are invented companies (Harbor Light Systems, Pine Vale Packaging, Mayridge Land Trust, Alder Ridge Medical, North Pier Logistics) with 14-19 line extracts no EDGAR filing looks like, each one a single trap from 001-005 restaged: 006 and 009 the 10-Q column (004), 007 no balance sheet plus noncontrolling share (003, 005), 008 no unit and newest-first columns, 010 noncontrolling share (005). Weakest: 007 and 010, which repeat 003/005 with toy numbers. |
| Difficulty | Easy | Easy; the new files are shorter than the real ones, so easier still, except 010 whose answer hinges on reading `—` as 0. |

- Open points from the staff review: the dash-as-0 parsing is still unstated in SKILL.md and is now load-bearing: 010's expected `Net income: 0` comes only from `—` (files/010/north_pier.txt:13; filings.py:51-52). An agent that reports `none` for it, which the skill's `none` rule could suggest, fails.
- New problems:
  - Data not real: 006-010 are hand-made filings of nonexistent companies, while README.md:40 requires starting files to be "what the person actually has, in the form they have it"; nobody holds a 10-K of a company that does not file one. 001-005 used real EDGAR text.
  - 007's row "Net loss attributable to Pine Vale Packaging Inc. 23 29 (3)" (files/007/pine_vale_annual.txt:12) is labelled a loss but shows positive figures for 2023 and 2024; and the noncontrolling share (15) exceeds total net income (12), which no real statement in this form would show.
  - 009's prompt calls a Form 10-Q a "half-year filing" (use-cases/009.json) and names Q2 itself, so the three-month column trap is given away in the prompt.
  - `./run.sh check task=pt-edgar-extractor` fails only on "use-cases/ must hold exactly 001.json ... 005.json", as expected for a 10-case task.
- **Suggested decision: revise-needed** — move from done to revise-needed: replace 006-010 with real EDGAR extracts (as 001-005 are) whose prompts don't narrate the file, and either state in SKILL.md that a dash means 0 or drop 010's dash.
