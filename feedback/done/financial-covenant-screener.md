# [ ] financial-covenant-screener

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, loan covenants

Difficulty: Easy
  - Reason: Each borrower needs two divisions; the care is in converting amounts given in thousands and millions, using only the tested year, and the edge cases (a missing figure or zero earnings make a test impossible, a ratio exactly on the limit passes)

Skill summary: A bank lends money to companies on condition that they stay healthy, for example "your debt must stay under 3.5 times what you earn in a year". Once a year the bank checks this: for each company it divides two numbers from the company's yearly figures and says whether the company still meets the condition (pass), breaks it (fail), or cannot be checked because a number is missing

Background (non-technical general description): When a bank lends money to a company, the loan agreement usually sets conditions the company must keep meeting, called covenants: for example, its debt must stay below 3.5 times its yearly earnings, and its earnings must be at least 3 times the interest it pays. Each year bank analysts take the companies' reported figures and check who still meets them, because a company that fails is a warning sign for the bank. The rules are summarized in the skill

## [ ] Task prompt

- Example: Can you run the FY2024 covenant tests on the borrowers in the attached spread export? Same terms for all four facilities, max total leverage of 3.50x and minimum interest coverage of 3.00x. I need each one's ratios and whether it's in compliance.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any lender or credit analyst can use it, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any borrowers, year and covenant limits
- Reasonable: Yes
  - Reason: Lenders test leverage and coverage covenants every year
- Why this specific skill: It fixes the usual conventions: convert thousands and millions before dividing, a ratio exactly on the limit passes, and a missing figure or zero earnings means the test cannot be done
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each borrower's result and ratios and the overall result, as the prompt asks. The expected lines are computed by screen.py from the case's export (or the told figures), not pasted. The line format and rounding are in the skill's Output format
- Too vague, what it would miss: Not too vague; every line is compared exactly, including both ratios to two decimals
- Corner cases: The order of the lines is not checked (covenants.py check_screen only tests that each line is expected), which is more lenient than the skill. A negative ratio rounds away from zero (ROUND_HALF_UP), and the skill only says half up, but no case has such a ratio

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
| Decision | done (boxes not ticked) | Still holds: only cases 006-010 were added; SKILL.md, screen.py, covenants.py and 001-005 are unchanged. |
| Task prompt | Natural: an analyst asks for FY2024 covenant tests on an attached spread export | Still natural: "I'm waiting for the final spreads on a couple of the nursery loans. Where does the FY2025 portfolio stand on a 4x maximum leverage test and 2x minimum interest coverage with what's in the system now?" (007). 008 ("Our dashboard shows exactly 2.50x") and 009 ("Two subsidiaries reported losses and one had an interest credit") point at their traps. |
| Skills | screen-covenants: convert units, tested year only, exact ratio vs limit, missing/non-positive denominator untestable, fixed answer lines | Unchanged. 006 now exercises the existing rule "unless the person names which ones" (SKILL.md:14). |
| Verifier | expected lines computed by screen.py from the case's export; every line compared exactly | Unchanged and still code-computed from each case's own CSV (verifier_006-010 call `from_export` + `expected`); 006 filters to the two borrowers the prompt names, as the skill says. No rule beyond the skill. |
| Use cases | 001-005 | 001-010, all FY2025 exports. 006 named subset (Harbor Yarn excluded) with both ratios exactly on the limits; 007 figures missing for FY2025 but present for FY2024 (insufficient data); 008 coverage 2.4995 vs 2.5005, both showing 2.50 (one fails); 009 negative EBITDA, negative EBIT (coverage -2.29 fails), negative and zero interest; 010 a borrower with only FY2024 figures is left out, 2.345 rounds half up to 2.35 and passes, coverage exactly 3.10. Weakest: 009 repeats 004's rules (negative EBITDA, negative interest, negative EBIT); 008 repeats 001's exact-vs-rounded rule (Bexley 3.5004x) on coverage; 007 repeats 002's missing-figure-other-year rule. Data are invented but realistic and not templated. |
| Difficulty | Easy | Easy; 006 (subset) and 010 (borrower with only an old year, half-up display) add two new ways to slip. |

- Open points from the staff review: line order still not checked (covenants.py:54 only tests membership and count), still more lenient than the skill. Negative-ratio rounding direction is still unstated in the skill, but 009's only negative ratio (-3.2/1.4 = -2.2857) is not a tie, so it does not matter.
- New problems: none. `./run.sh check task=financial-covenant-screener` reports only the expected "exactly 001.json ... 005.json" problem; the EXPECTED lines above were computed by importing each verifier.
- **Suggested decision: done** — the five new cases are code-computed from their own exports and each adds a distinct trap; 007-009 partly repeat rules 001-004 already test, but with different data.
