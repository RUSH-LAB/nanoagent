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
