# [ ] mortgage-payoff

Author: vedant-80
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, mortgage loans

Difficulty: Medium
  - Reason: The agent has to play out hundreds of months to the cent (interest rounded each month, a smaller last payment) rather than use a formula, and spot loans that never pay off, such as a payment that only covers the interest or one so close to it that payoff would take over 100 years

Skill summary: A homeowner asks how much sooner they would pay off their mortgage, and how much interest they would save, by paying a bit extra each month; it plays out the loan month by month, with and without the extra payment, and reports how many months each way takes, the total interest and the savings; for example, $200,000 at 5.5% paying $1,500 a month takes 207 months and $109,805.22 in interest, while adding $250 a month takes 163 months and saves $25,870.61, and a payment that only covers the interest never pays the loan off

Background (non-technical general description): A fixed-rate mortgage is a home loan repaid in equal monthly payments, where each month's interest is charged on the remaining balance. Homeowners often ask how much sooner they would finish, and how much interest they would save, by paying a bit of extra principal each month. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Mortgage question: I owe $200,000 at a fixed 5.5%, my P&I payment is $1,500 a month, and I'm thinking of adding $250 extra toward principal every month. How long until it's paid off and how much interest do I pay, versus just paying the $1,500?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a fixed rate mortgage can use it, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any balance, rate, payment and extra payment
- Reasonable: Yes
  - Reason: Homeowners often ask when a mortgage ends and how much an extra payment saves
- Why this specific skill: It fixes the rounding of monthly interest, the never pays off cases and the 1200 month limit
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the payoff months, interest and savings the prompt asks for. The expected lines come from a Decimal replay in verifiers/oracle.py of the loan figures typed into each verifier from its prompt. Every line it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all six lines exactly, including never and n/a
- Corner cases: Case 005 ($500,000 at 7% paying $2,917, just 33 cents over the first month's interest) would take about 130 years, so the skill's 1200-month limit makes the baseline "never", which matches what a homeowner should hear. case 003 has a payment equal to the first month's interest so the baseline is never, which the skill covers with its not more than rule, and case 002 gives Months saved 0 and Interest saved $0.00, which follow from the skill's formula but are not shown in it

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #92 (vedant-80, vjb5): vjb5: use cases 006-010 for three tasks, and two new tasks (debt-payoff-plan, tax-refund-estimate)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json (facts in the prompt, no files) and verifiers/verifier_006-010.py added, each calling the task's existing solver with the facts the prompt states; skill, solver and cases 001-005 unchanged. 006 $1,180.45 left with $500 extra; 008 $250,000 at 8% paying $1,500 plus $100, below the interest even with the extra, so neither schedule pays off; 010 a $2,140 bill of which $1,482.13 is principal and interest (escrow in the statement total)
- Review points it touches: Verifier, Corner cases: 008 adds a payment below the interest even with the extra (both never), next to cases 003 and 005; 010 adds escrow in the statement total. Task prompt: five more prompts, one with the payment to separate from escrow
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
| Decision | done | Still holds: PR #92 only added cases 006-010 and their verifiers; skill, payoff.py, oracle.py and 001-005 are unchanged (`git diff 5e473e8e4 HEAD` shows 10 added files only). |
| Task prompt | Natural (001 quoted) | Still natural: 010 opens "My monthly mortgage bill is $2,140, but the statement says $1,482.13 of that is principal and interest and the rest goes to escrow..." — a homeowner reading their statement, facts in prose, no files. |
| Skills | Bundle; month-by-month cents simulation, never rules, 1200-month limit, six-line output | Unchanged (skill/simulate-payoff/SKILL.md not in the diff). |
| Verifier | Decimal replay in oracle.py of the loan typed from each prompt; all six lines compared exactly | Same: each new verifier calls `answer(...)` from payoff.py with the prompt's balance, rate, payment and extra (e.g. verifier_010.py: 26840000, 525, 148213, 30000); no rule outside the skill. |
| Use cases | 001-005 | 001-010. 007 ($425,000 at 6.75%, $2,756.54) baseline takes 361 months with a $2.27 last payment, a real trap for 360-month assumptions; 010 needs the P&I split from the escrow total; 006 (one month left, extra saves $0.00) differs from 002 (no extra). Weak: 009 ($147,890.12 at 3.25%, +$75.50) is an ordinary extra-payment case like 001; 008 (both never, payment below interest) repeats the never path of 003/005. |
| Difficulty | Medium | Medium, unchanged; 006 and 009 are easier than the rest. |

- Open points from the staff review: the review raised no issues (Feedback from human on verifiers: TBA); the 002 note that Months saved 0 / $0.00 is not shown in the skill still applies and now also to 006 (verifier_006 expects `Months saved: 0`, `Interest saved: $0.00`), but follows from the skill's formula in SKILL.md "Two schedules".
- New problems: none. `./run.sh check task=mortgage-payoff` fails only on the expected "use-cases/ must hold exactly 001.json ... 005.json" line.
- **Suggested decision: done** — the PR adds five correct, natural cases computed by the existing verifier code, with no change to skill or verifier; 009 and 008 add little beyond 001 and 003.
