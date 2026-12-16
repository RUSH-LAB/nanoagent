# [ ] restatement-aware-growth-calculator

**Decision: Revise. Real filings and a real need (revenue growth as it could be known on a date, after a company restated a year), but the attached tracker export already lists every filing's figure and date, leaving a filter and a division; have the person ask only the question and the agent find the original and amended 10-K filings on SEC EDGAR itself, keeping the traps (a restatement replaces the original only once published, units in thousands or millions)**

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, company financials

Difficulty: TBA
  - Reason: TBA

Skill summary: It works out a company's year-over-year revenue growth as of a given date from its filings, using the restated figures published by then and putting thousands and millions on the same scale

Background (non-technical general description): Public companies file financial reports with regulators, and they sometimes later publish an amended filing that restates earlier figures. Filings may also state amounts in units, thousands or millions. Financial analysts compute year-over-year revenue growth and need to use the figures that were known as of a particular date

## [ ] Task prompt

- Example: Spire Global: revenue growth from fiscal 2023 to fiscal 2024, as things stood on July 1, 2025. The export from our filings tracker is attached.
- Natural or too structured: Too structured
  - Reason: An investor would not have a filings tracker export listing every filing's revenue and date

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the tracker's filings.csv columns and follows its restatement and as-of date rules
    - Why bundle: Any analyst working with company filings can use it, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any company, years and as-of date in the export
- Reasonable: No
  - Reason: The need is real, but the attached export already does the hard part, finding each filing's figure
- Why this specific skill: The rule that a later amended filing replaces the original, and the statuses for missing or undefined cases
- Could other common skills do it: No
  - Reason: The picking rule, the status names, the rounding and the answer format are only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks status, filings, currency and growth. The expected lines are computed from the case's filings.csv by a solver (growth.py), and the format rules are all in the skill
- Too vague, what it would miss: Not too vague; it compares every line exactly, with only the number of decimals free on Earlier and Later
- Corner cases: A tiny negative growth rounds to -0.00 in the solver (the Decimal keeps its sign) while the skill does not say how to write it. Two filings with the same published date would also pick the first row, which the skill does not say

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #87 (ce52-rice, hw105): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py), each attaching a filings.csv tracker export; skill and solver unchanged
- Review points it touches: Decision (revise: the person should ask only the question and the agent find the original and amended 10-K): not addressed; the new prompts still attach the tracker export. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Revise: the tracker export already lists every filing's figure and date; the agent should find the 10-K and 10-K/A on EDGAR itself | Still holds: all 10 cases attach the same filings.csv export, so the work is still a filter and a division |
| Task prompt | Too structured: an investor would not have a tracker export | Still attached, now without being mentioned: 006 "I need to reproduce the FY2023 to FY2024 revenue change we would have shown for Kestrel Wharf at close of business on April 30, 2025. There have been several corrections since the earnings release." Reads naturally, but 007 ("during the reporting currency transition"), 008 ("had to claw back some licensing fees") and 009 ("returns outstripped sales") name the trap the case tests |
| Skills | Picking rule, statuses, rounding, format; reasonable: No (export does the hard part) | Unchanged (`skill/revenue-growth/SKILL.md` not in the PR diff) |
| Verifier | Computed by growth.py from the case's filings.csv; every rule is in the skill | Unchanged growth.py; verifier_006–010 call `expected()` on their own filings.csv. Expected: 006 calculated 12.98%, 007 missing_evidence (USD vs EUR), 008 undefined_base (-47500), 009 calculated -101.25%, 010 missing_evidence (FY2024 filed the day after the as-of date). No rule outside the skill |
| Use cases | 001-005: real EDGAR filings (Spire, Stran, Advanced Energy, Madrigal, Hims & Hers) | 001-010: 006-010 each test a different branch (as-of-day amendment and mixed units, currency mismatch, negative base, negative later, not yet filed), but all five are invented companies (Kestrel Wharf, Fjordlight Marine, Mistral Royalties, Bracken Devices, Plover Instruments) with made-up accession numbers, not real filings |
| Difficulty | TBA | Still low: 006 needs the as-of-day tie (2025-04-30 counts) and three unit scales; the rest are one filter and one branch each, often named in the prompt |

- Open points from the staff review:
  - Export attached instead of EDGAR lookup: still open; `use-cases/006.json`–`010.json` all attach `filings.csv`.
  - Tiny negative growth rounding to `-0.00` not stated in the skill: still open (`verifiers/growth.py:44` formats the signed Decimal; SKILL.md has no rule). No case hits it.
  - Two filings with the same published date pick the first row, not stated in the skill: still open (`verifiers/growth.py:26`); no case 001–010 has such a tie.
- New problems:
  - Cases 006–010 are fictional data: invented companies and accession numbers (e.g. `use-cases/files/006/filings.csv`, CIK prefix 0001824001 "Kestrel Wharf"), against README's real-data rule; 001–005 used real EDGAR filings.
  - Prompts 007, 008, 009 give away the case's trap (currency transition, clawback, returns outstripping sales).
  - `./run.sh check task=restatement-aware-growth-calculator` reports only the expected "exactly 001.json ... 005.json" problem.
- **Suggested decision: revise-needed** — The staff's main point (find the filings on EDGAR instead of reading an attached export) is untouched, and the new cases 006–010 add fictional filings that would need replacing with real ones.
