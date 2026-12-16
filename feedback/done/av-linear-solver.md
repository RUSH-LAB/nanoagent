# [ ] av-linear-solver

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, linear equations

Difficulty: Medium
  - Reason: The agent has to turn a story into equations, some with hidden facts such as "twice as many students as seniors", then solve them exactly with fractions; it must also notice when the facts repeat each other and leave more than one answer, or contradict each other and leave none, which is easy to miss

Skill summary: It solves a set of linear equations: for example, from several receipts that show only the total, it works out the price of each item, or says when the receipts contradict each other or don't give enough information

Background (non-technical general description): Systems of linear equations, where several facts each add up unknown amounts, are a core part of school algebra and arise in everyday cases such as recovering item prices from receipt totals. Depending on the facts there may be exactly one answer, none because they contradict, or many because they do not pin everything down. Exact fractions are used so that results are not rounded

## [ ] Task prompt

- Example: Our office does a coffee run every morning and the café's receipts only show the total, which is a pain for expenses. Monday we got two lattes, a croissant and an orange juice for $15.75. Tuesday was one latte, two croissants and two juices for $18. Wednesday three lattes and a juice, $17. How much is each thing?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a few unknowns and linear facts can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of linear facts
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It makes the agent give exact values and tell apart one, none and many solutions, in a fixed format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one, none or many and the exact values. The solution is computed by exact Gauss-Jordan elimination with fractions (linear.py:15-34) from the equations the task author wrote for each prompt. The format follows the skill's Output format, except that value spelling is checked more loosely than the skill says
- Too vague, what it would miss: Not too vague on the numbers, but the name before the colon is never compared (linear.py:94), so right values under wrong labels in the right order are accepted
- Corner cases: Values are compared as fractions (linear.py:97), so 4.50 or 6/4 is accepted where the skill requires 4.5 or 3/2. The elimination assumes a square system, which holds in every case

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #63 (aidenvierra, ahv5): av- tasks: add use cases 006 to 010 to each of the five tasks
- Merged: yes
- What changed: cases 006-010 added, each computing EXPECTED with the shared solver (linear.py): 006 four cafe item prices from an attached CSV of Monday orders and card charges (team_coffee_orders_nov.csv); 007 fruit prices where the third total is the sum of the first two (many solutions); 008 ticket prices from three nights' takings that contradict each other (no solution); 009 a homework system whose exact answer has fractions; 010 three kitchen roles' hourly rates from an attached CSV of hours and wage bills (wages_summary_Q3.csv). SKILL.md, env/, cases 001-005 and the solver unchanged.
- Review points it touches: Task prompt: five more prompts, two with the facts in an attached spreadsheet rather than the message. Difficulty: the review's reason (repeated facts leave many answers, contradicting facts none) is now exercised by 007 and 008 too.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Done (all sections filled, no blocking issue) | Still holds: PR #63 only added cases 006-010, `verifiers/sheet.py` and their verifiers; SKILL.md, env/, `linear.py` and 001-005 are unchanged. |
| Task prompt | Natural (coffee-run receipts, 001) | Still natural, e.g. 010: "I run the kitchen at a small restaurant and I'm putting together next year's budget, but payroll only gives me the weekly total…"; 006 and 010 put the facts in an attached CSV, as a real person would. |
| Skills | Bundle `solve-system`: exact elimination, one/none/many, fixed `<answer>` format | Unchanged. |
| Verifier | Exact Gauss-Jordan from the author's A, b; name not compared; values compared as fractions | Same `linear.py`; 006 and 010 now build A, b from the case's own CSV (`sheet.py:12-15`), 007-009 hard-code them like 001-005. No rule is checked that the skill does not state. |
| Use cases | 001-005: one (001, 004, 005), none (002), many (003) | 001-010. 006 (4 unknowns from CSV, flat white 3.85 … smoothie 5.9), 008 (none), 009 (8/7, -81/56, 0.375) and 010 (CSV, rates 14.75/18.2/22.5) add something. 007 is weak: built like 003 (third receipt = sum of the first two, total also summed), only the produce changed. 006 is the coffee-receipt story of 001 again, with a CSV and a fourth item. |
| Difficulty | Medium | Medium: the CSV cases add reading a sheet, 009 tests the mixed fraction/decimal format; 007 and 008 repeat the many/none traps of 003 and 002. |

- Open points from the staff review: label not compared — still open (`linear.py:94` matches `([^:]+)` and never uses group 1). Loose value spelling — still open (`linear.py:97` compares `Fraction(found[2])`, so `4.50` or `6/4` passes where the skill requires `4.5`/`3/2`). Square-system assumption — still holds: every case has as many facts as unknowns (006 is 4×4, the rest 3×3 or 2×2).
- New problems: 007 duplicates 003's construction (dependent third row) in a new setting; 008 reuses the same "third row = first + second" pattern with a changed total (75/55/35 = 40+35 / 25+30 / 15+20, $1,700 ≠ $1,750), so three of the ten cases rely on one trick. 009's prompt gives the approximate answers (x ≈ 1.14, y ≈ -1.45), which checks the agent but also hints it. Otherwise none; EXPECTED computes for all ten (one/none/many as described above), and `./run.sh check task=av-linear-solver` fails only on the expected 001-005 count line.
- **Suggested decision: done** — The new cases keep the natural prompts, real-looking data and code-computed verifier, and the verifier is unchanged; 007 is a weak near-repeat of 003 but not a blocker.
