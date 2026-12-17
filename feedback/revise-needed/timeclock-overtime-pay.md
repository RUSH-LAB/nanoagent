# [ ] timeclock-overtime-pay

**Decision: Revise. A real small-business payroll chore with real US rules (7-minute rounding, weekly overtime not pooled, meal break over 6 hours, overnight shifts, missing punches) and ten distinct cases, but the exports are invented: a generic CSV under different file names, not any real time-clock app's format. Rebuild each case's export in the actual format of a real time-clock app (for example Homebase, When I Work, Square, Toast, Deputy, ADP), varied across cases, with the verifier reading those real columns.**

Author: pahchangarg (pp63), Pahchan Garg, PR #102
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, payroll

Difficulty: Medium
  - Reason: One short script over a CSV of 9 to 68 shifts, but five rules interact: each punch is rounded before anything else, the 30-minute break applies only above 6 hours, overnight shifts stay on their start date (and so in its workweek), overtime is counted per Sunday-to-Saturday week, and missing punches are unpaid but listed; pooling two weeks or counting a Saturday-night shift on Sunday gives a plausible wrong answer

Skill summary: It works out each employee's regular hours, overtime hours and gross pay for a pay period from a time clock export, the way one company's payroll does it, and lists shifts missing a clock-out

Background (non-technical general description): Hourly workers clock in and out, and before each payday a manager turns those punches into hours and pay. Payroll has fixed habits: punches are rounded to the quarter hour, a long shift has an unpaid meal break, and hours past 40 in one week are paid at time and a half. Shifts that cross midnight and forgotten clock-outs make this easy to get wrong by hand. The exact rules are in the skill

## [ ] Task prompt

- Example: Payroll is due tomorrow for the two week period that just ended at the warehouse. I've attached the punch export from the clock. Could you give me everyone's regular and overtime hours and their gross pay? A couple of people worked a lot of extra shifts in the first week and then took time off in the second, so I want to make sure that's handled right.
- Natural or too structured: Natural
  - Reason: Each prompt reads as a manager's or a family member's message with the clock export attached (a café, a bar, a security company, a home aide paid by a relative, a forwarded note from a nurse manager). 002, 005 and 006 name the situation their rule decides ("took time off in the second", "never know when the meal break kicks in", "Saturday night shifts that ran into Sunday morning"), which a real manager could well say, but it points the agent at the rule

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: The rounding rule, the 6-hour break threshold, the Sunday-to-Saturday workweek, counting an overnight shift on its start date and not paying a shift with no clock-out are one employer's payroll policy, not a general standard
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any pay period's export from that clock, one or two weeks, with or without a wage column
- Reasonable: Yes
  - Reason: The 7-minute rounding and weekly 40-hour overtime follow common US practice (FLSA); the rest is a plausible house policy, stated fully
- Why this specific skill: Without it the agent would guess the rounding, the break threshold, the workweek start and how to treat missing punches; each changes the answer
- Could other common skills do it: No
  - Reason: A general spreadsheet or payroll skill would not know this employer's rounding, break and workweek rules

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/payroll.py renders each case's own CSV with the run's dates, rounds each punch, takes the break, keeps overnight shifts on their start date and sums per Sunday week (payroll.py:36-70), with Decimal and half-up rounding of the final pay; 003 types the wages from its prompt, the others read them from the CSV. Every rule it applies is in SKILL.md
- Too vague, what it would miss: Not too vague; every employee line and every missing-punch line is compared exactly after collapsing whitespace, and the line count must match (payroll.py:80-92)
- Corner cases: Past midnight is decided from the raw punches (payroll.py:38), while the skill says "the out time is earlier in the day than the in time" without saying raw or rounded; they differ only for a punch within 7 minutes of midnight, which no case has. HEADERS lists column aliases (Name, In, Out, Rate, Hourly Rate) that no case uses (payroll.py:14). A shift missing its clock-in, not its clock-out, is not covered by the skill or any case. Names are sorted with Python's order, the same as A to Z for every name in the cases

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #102 (pahchangarg, pp63): Pahchan Garg (pp63) - task submissions
- Merged: yes (new task). ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task: env/ (no dependencies), skill/weekly-overtime-pay/SKILL.md, use-cases/001-010.json (relative dates) with files/ (one time-clock CSV export each, such as PayPeriod_Punches.csv, guard_shifts.csv, kitchen_timeclock.csv), verifiers/payroll.py (Decimal, half-up rounding) and verifier_001-010.py, each computing EXPECTED from the case's own CSV (003 takes the wages from the prompt). It works out weekly overtime pay from a two-week time-clock export: punches rounded to the nearest quarter hour, a meal break taken off shifts over 6 hours, a shift past midnight counted on its start date, missing punches, overtime per Sunday-to-Saturday week, not pooled over the two weeks
- Review points it touches: New task with no staff review yet; every field above is empty. For the review: 002 ('took time off in the second, so I want to make sure that's handled right') and 006 ('Saturday night shifts that ran into Sunday morning') point at the rule each case tests; 008's prompt repeats the wage the export already holds
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, all computed from the case's CSV (checked with the run date 2026-12-16). They differ in substance: 001 one week with overtime for three of four; 002 two weeks where pooling to 80 would give Hector Alvarez (64.25 + 8.00) and Gina Park no overtime; 003 no wage column, wages from the prompt, bar shifts past 2-3 AM; 004 two missing clock-outs, one employee (Sam Whitaker) with only a missing shift, so a $0.00 line; 005 short lab shifts on the 6-hour boundary (Tara Lindqvist 8:07-2:07 rounds to exactly 6:00, no break); 006 Saturday-night guard shifts that must stay in the earlier workweek; 007 no overtime and no missing punch, the plain case; 008 one person whose 79.75 hours over two weeks hide 7.75 overtime; 009 12-hour nurse shifts, overnight, two missing punches listed in export order (Maya Goldberg before Ines Duarte); 010 68 rows, Aaron Fox at exactly 40 + 40, Farah Aziz with 25.25 overtime, one missing punch. Data is hand-made but realistic (odd minute punches, real-looking wages); all ten exports share the same column layout (`Employee,Department,Date,Clock In,Clock Out[,Wage Rate]`), so no case tests a different clock's format. Prompts are each written for their own person, not from a template. Weakest: 007 (only rounding and breaks); 008's prompt repeats the wage the CSV already holds, harmless.
- New problems: none blocking. The unused column aliases in payroll.py:14 are dead code. `./run.sh check task=timeclock-overtime-pay` fails only on the expected 001-005 line (the case set has 10).
- **Suggested decision: done** — move from new to done: natural requests with a real attachment, rules that change the answer in nearly every case, and a verifier that computes every answer from the case's own CSV.
