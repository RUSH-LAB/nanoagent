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
