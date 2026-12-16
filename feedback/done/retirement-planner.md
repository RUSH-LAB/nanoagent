# [ ] retirement-planner

Author: vedant-80
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, retirement planning

Difficulty: Easy
  - Reason: A year-by-year loop; the traps are someone who can already retire now (case 003), savings that run out because spending is above income (case 004), never reaching the goal by 100 at a low return (case 005), and using the person's own rates over the defaults

Skill summary: Someone asks "when can I retire?"; using the 4% rule (you can stop once your savings are 25 times your yearly spending), it grows their savings year by year from their age, savings, take-home pay and spending, with their expected returns, raises and inflation, and finds the first birthday they reach it, or says when it never happens; for example, at 50 with $2.2M invested, $200k take-home and $100k spending, they can retire at 52

Background (non-technical general description): The 4% rule is a popular retirement guideline saying a person can sustainably withdraw about 4% of their invested savings each year, which means they need roughly 25 times their annual spending saved. People planning for financial independence use it to estimate the earliest age they could stop working. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Just turned 50 and my wife keeps asking when I can stop working. We've got $2.2M invested, I take home about $200k a year after tax, and we spend around $100k. Going by the 4% rule, what age are we looking at?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone planning retirement can use it, and it can work together with other personal finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any age, savings, income and spending
- Reasonable: Yes
  - Reason: People really ask when they can stop working under the 4% rule
- Why this specific skill: It fixes the exact year-by-year steps, the defaults and the cent rounding so the answer is one number
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the age, reason and balances the prompt leads to. The expected lines come from a Decimal replay (oracle.py) of the facts typed in each verifier, which match the prompts, and every line format is in the skill
- Too vague, what it would miss: Not too vague; it compares every line exactly, down to the cent of Investments and Required
- Corner cases: The checker also compares the final balance to the cent, which depends on the skill's own order of growth and rounding, though the person asked only for the age; and case 001 gives no rates, so its answer rests on the skill's default 9% return, a higher return than most retirement calculators assume. None found; the cent-exact balance depends on the rounding and order the skill states. A dollar sign or a thousands separator in the money lines is rejected, as the skill says

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #92 (vedant-80, vjb5): vjb5: use cases 006-010 for three tasks, and two new tasks (debt-payoff-plan, tax-refund-estimate)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json (facts in the prompt, no files) and verifiers/verifier_006-010.py added, each calling the task's existing solver with the facts the prompt states; skill, solver and cases 001-005 unchanged. 006 terse (28, $60k, take-home $95k, spend $48k); 008 a frozen salary against 4% inflation, never reaching the goal by 100; others cover gross vs take-home pay, two accounts to add and a terse every-rate request (010)
- Review points it touches: Verifier, Corner cases: 008 adds a goal never reached by 100; 006 gives no rates, so like case 001 it rests on the skill's default return. Task prompt: five more prompts, some terse
- Your update:

### PR #93 (vedant-80, vjb5): vjb5: dsh-pyrun harness (run_python tool), gpt-oss-120b model, and final report
- Merged: yes (it adds harnesses/dsh-pyrun, a dsh variant with an MCP run_python tool, the model openai/gpt-oss-120b on DeepInfra in benchmark/run.py and benchmark/config.yaml, and reports/vjb5/). Checks on the merged result: uv run ruff check . passes; this task passes check with the case list widened to 001-010, and plain check fails only on the expected 001-005 line
- What changed: no task change beyond PR #92: it carries #92's task commits, identical to what #92 merged
- Review points it touches: none beyond PR #92's
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: skill, solver (`retire.py`, `oracle.py`) and cases 001-005 are unchanged; PR #92 only adds 006-010. |
| Task prompt | Natural (001: "Just turned 50 and my wife keeps asking when I can stop working...") | Still natural. 007 opens "I'm 40 and finally getting serious about retirement. My salary is $140,000 but after taxes and everything I take home about $98,000..."; 006 and 010 are terse ("38, 1.1M invested, 120k net, 60k spend...") but read like real forum shorthand. |
| Skills | Bundle; 4% rule, defaults 9%/2%/2%, cent rounding, fixed output lines | Unchanged (`skill/project-retirement/SKILL.md`); it already states take-home only ("never estimate it from a gross salary"), which 007 now tests. |
| Verifier | Code replay of the prompt's facts, exact lines to the cent | Same: each `verifier_006-010.py` calls the existing `answer(...)` with the prompt's facts (e.g. 007 `income_cents=9800000`, not the $140k salary; 009 `investments_cents=47000000` = $350k + $120k; 008 `wage_bps=0`). No rule beyond the skill. |
| Use cases | 001-005 | 001-010. Answers: 006 43, 007 61, 008 never (not by 100), 009 56, 010 42. 007 (gross vs take-home) and 009 (two accounts to add) test new steps; 008 is a second "not by 100" but by a different cause (frozen pay vs 4% inflation, balance still $626,644.20) than 005 (2% return). 006 (all defaults, like 001) and 010 (all rates given, like 002) are plain goal-reached runs and add little. |
| Difficulty | Easy | Easy, unchanged; 007 and 009 add one small trap each. |

- Open points from the staff review: the review raised no issues to fix (Feedback from human on verifiers: TBA). Its corner-case note that the cent-exact balance depends on the skill's rounding still applies to all ten; the note that case 001 rests on the default 9% return now also applies to 006 (`verifier_006.py` passes no rates) and to the defaulted raise/inflation in 007 and 009.
- New problems: none. `./run.sh check task=retirement-planner` fails only on the expected "use-cases/ must hold exactly 001.json ... 005.json" line.
- **Suggested decision: done** — the PR adds five natural cases computed by the existing code with no skill or verifier change; 007, 008 and 009 add distinct traps, while 006 and 010 largely repeat 001 and 002.
