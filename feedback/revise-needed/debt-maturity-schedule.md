# [ ] debt-maturity-schedule

**Decision: Revise. Real 10-K tables and ten distinct questions, but two fixes before release: verifiers/debt_analysis.py:57-59 hardcodes `not disclosed` for Microsoft instead of computing it from the case's file (README: EXPECTED is never pasted), and the skill states almost no rules beyond the answer format (pick the named obligation, no subtotal double count, signs, a dash is zero), so it adds little a model would not do anyway; state the conventions the cases test. Also consider replacing 010, which repeats 005's shape.**

Author: ce52 (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction and calculation, corporate debt maturities

Difficulty: Easy
  - Reason: Every answer is one to four figures read or added from a small table; the care is in picking the right schedule or row (notes not leases, company excluding Ford Credit, borrowings not borrowings plus interest), keeping signs, and saying `not disclosed` when a bucket or fiscal year cannot give the exact period

Skill summary: An analyst gives a table from a company's annual report that lists how much debt comes due in each future year, and asks for some of those amounts, their total, a change between years, or a split. The skill says to check which debt, which company or unit and which years are meant, not to add a subtotal to its own rows, and how to write the answer lines

Background (non-technical general description): Companies borrow by issuing notes and bonds that must be paid back on fixed dates. Their annual report includes a table showing how much is due in each of the next five years and after. Treasury staff and analysts use these tables to plan cash: how much must be repaid next year, whether a reserve covers it, why a year's total jumps. The tables are easy to misread, because a report can have several similar tables (leases next to notes), subtotal rows, different business units, and fiscal years that do not match calendar years

## [ ] Task prompt

- Example: I'm preparing a three-year cash plan using Apple's September 2024 filing. How much principal on Apple's notes comes due in each of fiscal 2025, 2026, and 2027, and how much is that altogether? Please give the amounts in millions of dollars.
- Natural or too structured: Natural, with fixed labels in most prompts
  - Reason: Each reads like an analyst's short question; 003-010 add "Label the figures ..." so the answer can be checked, and 003, 008 and 009 name the trap up front ("Our treasury memo describes the full 8,402 ... as principal", "A colleague labeled the 2027 figure as a calendar-year maturity")

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any treasury or credit analyst reading maturity tables can use it beside other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any company's maturity schedule; only two sentences point at specific traps (lease schedule beside notes, subtotal rows)
- Reasonable: Yes
  - Reason: Reading the right maturity schedule and period is routine debt analysis
- Why this specific skill: It fixes the conventions: the named obligation and entity only, no subtotal added to its rows, keep the sign of changes, a dash means zero, `not disclosed` when the period cannot be exact, and the `<answer>` line formats
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: Each verifier computes its expected lines from its own case's CSV at import (verifier_001 with its own parser, 002-005 through debt_schedule.answer_lines, 006-010 through debt_analysis.answer) and compares every `Label: value` line in order, integers exactly, separators and a leading plus allowed as the skill says
- Too vague, what it would miss: Not too vague; every requested figure and label is checked
- Corner cases: debt_analysis.py:57-59 hardcodes Microsoft's `Calendar 2027: not disclosed` (correct, since only June fiscal-year buckets are given) rather than deriving it; `not disclosed` must be exactly lowercase as the skill writes it; any extra line inside the answer block fails, which the skill's "one line per" implies

Feedback from human on verifiers:

## Updates from student PRs

### PR #87 (ce52-rice, ce52): Tasks (ce52, hw105): Five new financial tasks and five extended tasks

- Merged: yes
- What changed: new task: skill analyze-debt-maturities, env/, solvers verifiers/debt_analysis.py and debt_schedule.py (Apple, Amazon, Microsoft maturity extracts), cases 001–010 with their starting files and verifiers/verifier_001–010.py
- Review points it touches: All fields are new. Task prompt: short analyst questions over one attached filing CSV each. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases; verifier_001 parses its CSV and reads the reply with its own code rather than the shared solver
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 are different companies' real 10-K tables (Apple, Ford, Disney, FedEx, Caterpillar, Amazon, Meta, Goldman Sachs, Microsoft, Citigroup), each a different question: notes beside a lease table (001), one segment's subtotal row (002), borrowings vs interest (003), principal to carrying amount (004), segment change 2028 less 2027 (005), reserve run-out year and shortfall (006), grouped 2025-2026 dash row (007), 2030-thereafter bucket that cannot give 2030 (008), fiscal vs calendar year (009), entity change 2026 less 2025 (010). Weakest: 010 repeats 005's shape (signed change per unit plus consolidated, read off rows); 002 and 004 copy values already printed in the table (Ford's total row, FedEx's subtotal, adjustment and total); 008's "Combined bucket" equals the table's own total column (102,626). Expected values (computed by importing each verifier): 001 10930/12342/9936/33208, 006 2027/6500, 007 2027/4250, 010 17940/724/-9670/8994.
- New problems: none blocking. `./run.sh check task=debt-maturity-schedule` reports only the expected "exactly 001.json ... 005.json" problem. Three copies of the answer-block grader (verifier_001.py:35-51, debt_schedule.py:50-63, debt_analysis.py:74-94) and two solver modules could be one; debt_analysis.py:57-59 hardcodes `not disclosed` for Microsoft instead of computing it.
- **Suggested decision: done** — move from new to done: real data, ten distinct questions, answers computed by code from each case's file, and every trap is a rule the skill states; 010 and 005 overlap in kind.

