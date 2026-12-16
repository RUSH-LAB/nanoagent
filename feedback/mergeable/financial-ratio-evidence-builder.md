# [ ] financial-ratio-evidence-builder

**Decision: Mergeable into financial-covenant-screener, which is kept. Same job (compute standard health ratios from a company's figures, minding units and missing data), with only two other ratios (current ratio and return on assets); it can be merged into one task with several ratios later, and two of its companies (Norrland Timber, Alpenrand Medical) are invented and should be replaced with real ones then. The author gets credit**

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, financial statements

Difficulty: TBA
  - Reason: TBA

Skill summary: Given a company's financial tables, it computes one of two standard health numbers for a year: whether the company can pay its bills due within a year (money and things it can turn into cash soon, divided by bills due soon), or how much profit it makes for what it owns (profit divided by the average of what it owned at the start and end of the year, as a percent)

Background (non-technical general description): Before lending to a company, selling to it on credit, or investing in it, people check how healthy it is with a few standard numbers worked out from its official financial tables. Two of the most common are the "current ratio" (can it pay what it owes in the next year?) and "return on assets" (how much profit does it make from what it owns?). The tables are often written in thousands or millions, so the amounts have to be put in the same units before dividing

## [ ] Task prompt

- Example: I'm looking at B&G Foods for the food sector screen and want their return on assets for fiscal 2024. I copied the income statement and balance sheet out of their 10-K into the attached CSV.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any analyst can use it on any company's statements, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any company, year and the two ratios
- Reasonable: Yes
  - Reason: Credit and screening teams compute these ratios from reported statements
- Why this specific skill: The skill fixes which lines to use, the average of assets and how to treat units and missing data
- Could other common skills do it: No
  - Reason: The choice of lines (consolidated net income, average total assets), the missing data and undefined results and the rounding are only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each ratio asked for, in order. The expected lines are computed from the case's CSV by statements.py and ratio.py, not pasted. The line format, the percent sign and the missing data and undefined words are in the skill's Output format
- Too vague, what it would miss: Not too vague; every line is compared exactly, to two decimals
- Corner cases: A tiny negative return would show as -0.00%, which the skill does not cover, but no case has one. Lines are compared by position, so ratios in a different order than asked are wrong, as the skill says

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #87 (ce52-rice, hw105): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); skill and solver unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases. Decision (mergeable into financial-covenant-screener): unchanged by this PR
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into financial-covenant-screener: same job, two other ratios; replace the invented Norrland Timber and Alpenrand Medical with real companies | Still holds: PR #87 added cases only, the job and the two ratios are unchanged, and it adds five more invented companies |
| Task prompt | Natural (B&G Foods ROA from a 10-K CSV) | Mostly natural, e.g. 006: "Can you settle a disagreement about Orchid Dockworks' FY2025 ROA? The owners' letter says the parent made money…". 007, 009 and 010 spell out the answer order ("Give me FY2023 first, then…", "(FY2024 and FY2025 respectively)"), which reads written for the output format |
| Skills | Fixes the lines, average assets, units, missing data/undefined, rounding | Unchanged (`skill/compute-ratios/SKILL.md` not in the diff) |
| Verifier | Computed from the case's CSV by statements.py and ratio.py; exact two-decimal lines | Unchanged code; verifier_006–010.py call the same `lines(...)` on the case's own CSV. Each rule they hit (non-controlling interests, zero denominator, currencies, blank amount, halves away from zero) is stated in the skill |
| Use cases | 001-005 | 001-010. The new cases test things 001-005 did not: 006 net income incl. NCI (−2,010 vs parent +400) with an exact half (−1.005% → −1.01%); 007 zero current liabilities → undefined; 008 SEK balance sheet vs EUR income → missing data; 009 blank FY2024 net income and no FY2022 assets → missing data, with a parent-only trap line; 010 thousands vs millions and reversed column order. No template copy, but all five companies (Orchid Dockworks, Glenhaven Solar SPV, Vester Quay, Pinehaven Works, Rookfield Components) are invented with made-up figures |
| Difficulty | TBA | The new cases are harder than 001-005 (traps in three of five), but each mainly tests a skill rule the obvious reading skips, which is the intended kind |

- Open points from the staff review: invented companies to be replaced with real ones: still open and grown, 001-005 keep Norrland Timber and Alpenrand Medical (`use-cases/003.json`, `use-cases/005.json`) and 006-010 add five more invented ones (`use-cases/files/006/…010/`). The −0.00% corner: still not covered by any case; 006 is the closest (−1.01%). Merge into financial-covenant-screener: not done.
- New problems: all of 006-010 use invented companies and figures (against README's real-data rule); 006's figures are tuned to an exact half (−2,010 / 200,000 = −1.005%), a constructed edge rather than a real statement; 008's "from what we have" hints that something is missing. verifier_006–010.py lack the module docstring 001-005 have (cosmetic). `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem.
- **Suggested decision: mergeable** — The PR adds substantive new cases but changes neither the job nor the overlap with financial-covenant-screener; when merged, 006-010 should be rebuilt on real companies' statements like 001, 002 and 004.
