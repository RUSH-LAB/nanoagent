# [ ] financial-filing-fact-retriever

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, financial reporting

Difficulty: Medium
  - Reason: Finding one number in a few pages of tables is quick, but the right one sits next to look-alikes: last year's column, the half-year column beside the quarter, a segment's line beside the company total, and for the bank (Fifth Third) the right answer is that no operating income line exists

Skill summary: Given pages copied from a company's official yearly and quarterly financial reports, it finds one number the person asks for, such as "Intuitive Surgical's revenue in the second quarter of 2025", taking the right year or quarter, the whole company or one business, and the right line, and copies it exactly as printed; or it says the report does not print that number

Background (non-technical general description): Companies listed on the US stock market must publish official financial reports every year and every quarter, with tables of figures such as sales, profit and what the company owns. Investors and analysts look up single numbers from them all the time, for example to compare companies. It is easy to grab the wrong one: each table shows this year next to last year, a quarterly report shows the quarter next to the half year, and a figure for one business can look like the whole company's

## [ ] Task prompt

- Example: What were Freshpet's total assets at the end of fiscal 2025? I copied the statement pages out of their last few 10-Ks and 10-Qs as text, they're attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any analyst can use it for any company's reports, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any company, period and line in the attached reports
- Reasonable: Yes
  - Reason: Analysts look up reported figures for comp tables every day
- Why this specific skill: The skill says how to match period, scope and line and when to say not reported
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the value and unit the prompt asks for. The expected answer is read from the case's report files by filings.py (the one line matching company, period, scope and metric), not pasted. The Value and Unit lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the value digit for digit and the unit exactly, and not reported only when no line matches
- Corner cases: A value with separators (1,102,015) or a dollar sign is rejected, which the skill says. Any extra line in the answer, such as a source line, makes it wrong. Whitespace is collapsed

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #87 (ce52-rice, hw105): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); skill and solver unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Done: one figure picked by period, scope and line, or "not reported" | Still holds; the skill, filings.py and cases 001-005 are unchanged |
| Task prompt | Natural chat questions about one company's attached 10-K/10-Q pages | Still natural, e.g. 007: "Could you pull Q2 2025 net sales for Sealed Air's Protective business? I'm updating the packaging slide and the number I copied looks way too big for a single quarter." 009 ("Do these pages give ...?") gives away that the figure may be missing |
| Skills | retrieve-fact: matching period, scope and line, copying rules, Value/Unit answer block | Unchanged (no diff in skill/) |
| Verifier | filings.py reads the expected line from the case's own files; exact Value and Unit | Unchanged; verifier_006-010 call the same `answer(...)` with their own case folder, so every expected value is still computed from the files (006 -1750 USD thousand, 007 438.9, 008 4434, 009 not reported, 010 1375.0 EUR million). The new verifiers lack the one-line docstring the others have |
| Use cases | 001-005 | 001-010. 006 (prior-year quarter column of the Q2 2025 10-Q), 007 (segment quarter beside the six months), 008 (a 2023 figure only in the 10-K 2024's third column, with Intuitive Surgical's reports mixed in) and 010 (two look-alike company names, EUR vs USD) add new traps. 006/007/009 reuse 001's and 004's files byte for byte. 009 repeats 003's "not reported operating income" pattern on 004's company and segment. 010 is weak: a made-up company with a 12-14 line file |
| Difficulty | Medium | Medium; 006 and 008 (prior-year columns) are a bit harder, 009 and 010 easier |

- Open points from the staff review: none were raised (the verifier corner cases were noted as fine); still true, since `tasks/financial-filing-fact-retriever/verifiers/filings.py` is unchanged.
- New problems: case 010 uses made-up data, "Lindeveld Logistics NV" / "Lindeveld Leasing NV" (`use-cases/files/010/*.txt`), against README's real-data rule, and a Dutch NV reporting in USD thousands is unlikely. Case 009 (`use-cases/009.json`) is close to a duplicate of 003 (consolidated vs segment, but the same not-reported operating income answer) and its question signals the answer. `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem.
- **Suggested decision: done** — 006-008 are real, code-verified cases with new traps, and the reviewed core has not changed; staff may want 010 replaced with real filings (or dropped) and 009 reworded.
