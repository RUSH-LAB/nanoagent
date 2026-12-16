# [ ] college-savings

Author: vedant-80
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, personal finance

Difficulty: Medium
  - Reason: The agent writes a short script that follows the savings month by month and searches for the smallest monthly amount that pays every bill; the care is in the order of steps and the rounding, and in case 003, where the first bill is due now and the answer is an extra amount today instead

Skill summary: A parent says when their child starts college, how much they have saved and roughly what a year of college costs; it works out the smallest amount to save each month so every year's bill can be paid, allowing for savings growing and college getting more expensive, and says whether that fits what they can afford

Background (non-technical general description): Many families save for years ahead of college. Two things change while they wait: the money they put away earns some interest, and college gets more expensive every year. So "save $25,000 a year times four" is not the right target, and the monthly amount has to be worked out month by month until the last bill is paid. Parents ask this question all the time, often with a budget in mind such as "we can put in $600 a month". The exact way of working it out is summarized in the skill

## [ ] Task prompt

- Example: My son starts college in exactly ten years. We have $8,000 saved so far, and four years will cost roughly $25,000 a year in today's money. How much do we need to put away every month?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any family planning for college can use it, and it can work together with budgeting or tax skills
- Unique and specific to the task prompt: No
  - Reason: It works for any college savings question with these inputs
- Reasonable: Yes
  - Reason: Parents and students really need to know how much to save each month
- Why this specific skill: It fixes one way of doing the month-by-month math (the order of steps, rounding to the cent, and 5% growth and 4% price rise when the parent does not say), so there is one exact answer
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the six lines the prompt needs. The expected answer is computed by the solver in calculations.py from the numbers of each prompt (typed in each verifier, and they match the prompts), and every line format is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; all six lines are compared exactly, including the cents
- Corner cases: None found; case 003 covers the first bill due now, where no monthly plan works and the answer is the extra $4,204.62 needed today

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #92 (vedant-80, vjb5): vjb5: use cases 006-010 for three tasks, and two new tasks (debt-payoff-plan, tax-refund-estimate)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json (facts in the prompt, no files) and verifiers/verifier_006-010.py added, each calling the task's existing solver with the facts the prompt states; skill, solver and cases 001-005 unchanged. 006 a grandmother starting a fund, five-year program, fifteen years out; 007-009 include a cost raised at month 12 just before the first bill and a first bill due now that savings fully cover; 008 nothing saved, a one-year program 8 years out at 0% return; 010 a forwarded message with $21,500 in a 529, 6% cost growth and a $450 plan to check
- Review points it touches: Verifier, Corner cases: adds a 0% return (008) and a first bill due now that savings fully cover, next to case 003's first bill due now. The PR notes an unchanged issue in staff case 003: the skill does not say whether Saved at enrollment includes the extra savings asked for when no monthly plan works, and dsh and claude runs often add it. Task prompt: five more prompts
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
| Decision | Done (box unticked), Medium calculation task | Still holds: PRs #92/#93 only add cases 006-010 and their verifiers; skill, solver and 001-005 unchanged |
| Task prompt | Natural: "My son starts college in exactly ten years. We have $8,000 saved..." | Still natural: 006 "I just became a grandmother and want to start a fund for my granddaughter's college..."; 008 is lowercase chat, 010 a forwarded message from a spouse. Facts in prose, no structured input |
| Skills | Bundle; fixes step order, cent rounding, 5%/4% defaults | Unchanged since 5e473e8e4 |
| Verifier | Six lines compared exactly; expected computed by calculations.py from each prompt's numbers | Same: verifier_006-010 call `expected(...)` from plan.py with the prompt's facts (checked: 87 months for "seven years and three months", 0 bps for "no interest", M=12 for "a year from now"); no rule beyond the skill |
| Use cases | 001-005 | 001-010, different in substance: 006 five-year program 15 years out, budget short; 007 M=12, cost raised at month 12 before the first bill; 008 nothing saved, one-year program, 0% return; 009 M=0 with savings covering all bills (contribution $0.00, budget fits); 010 only inflation given (6%), return defaults to 5%. Realistic amounts, no template. Weakest: 009, the only M=0 case besides 003 |
| Difficulty | Medium | Medium; 007 (step 3 before step 4 at month 12) and 010 (one default, one given rate) add the most care |

- Open points from the staff review: the staff review raised none. The point PR #92 noted is still open: in case 003 (no monthly plan), `Saved at enrollment` is the balance without the extra savings (calculations.py:113-115 keeps `result = no_saving`), but SKILL.md:41 only says "the balance just before the first bill is paid", and does not say whether the extra amount needed today is counted.
- New problems: none in 006-010. The case 003 gap above can make a correct-minded agent fail line 2.
- **Suggested decision: done** — The new cases are distinct, natural and computed by code; the one skill change still wanted is a sentence in SKILL.md:41 saying `Saved at enrollment` leaves out the extra savings when no monthly plan is possible.
