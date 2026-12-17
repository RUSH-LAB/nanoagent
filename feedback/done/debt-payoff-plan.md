# [ ] debt-payoff-plan

**Decision: Done. A natural personal-finance question over the person's own debt list, a skill that fixes the ranking, rounding and limits a model would otherwise guess, and a verifier that replays the skill's month loop from each case's CSV. Case 007 (one car loan, no ranking or roll-over: the same job as mortgage-payoff) was replaced with a multi-debt case.**

Author: vedant-80 (vjb5)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, personal debts

Difficulty: Medium
  - Reason: The agent has to read a spreadsheet whose headings and column order vary, drop a totals row and paid-off debts, rank the debts (avalanche by default, snowball only when asked, with tie rules) and play out dozens of months to the cent with minimums and roll-over money, then catch the plans that are not possible or never finish

Skill summary: Someone with several debts and a fixed monthly amount asks when they will be debt-free and how much interest they will pay; the skill reads each debt's balance, APR and minimum from their list, ranks them once (avalanche, or snowball when asked), and each month adds interest rounded to the cent, pays every minimum, then sends the rest down the ranking; it reports the month each debt is paid off and the total interest, "not possible" when the amount is below the minimums and "never" past 600 months; for example, $900 a month on a Chase card, a Discover card and a Honda loan is debt-free in month 22 with $1,602.19 of interest

Background (non-technical general description): People paying off several credit cards and loans at once often put one fixed amount toward all of them each month: every debt gets its minimum, and the extra goes to one debt at a time. The avalanche method sends the extra to the highest interest rate first, which costs the least; the snowball method sends it to the smallest balance first, for quick wins. The rules are summarized in the skill.

## [ ] Task prompt

- Example: I finally put all my debts in a spreadsheet, it's in this folder. I can put $900 a month toward them in total. If I stick to that, when will I be debt free and how much interest will I end up paying along the way?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone paying several debts from one monthly amount can use it, and it can work together with other finance skills such as a budget or mortgage-payoff
- Unique and specific to the task prompt: No
  - Reason: It works for any list of debts, any monthly amount and either method
- Reasonable: Yes
  - Reason: Avalanche and snowball plans are what debt payoff calculators and budgeting guides give people
- Why this specific skill: It fixes what calculators differ on: the ranking once at the start and its ties, interest rounded half up each month, minimums before the extra, the default method, and the "not possible" and 600-month "never" answers
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the debt-free month, total interest and each debt's payoff month that the prompt asks for. The expected lines come from verifiers/debts.py, which reads the case's own CSV (naming its column headings, dropping a totals row and zero balances) and replays the skill's month loop in integer cents; each verifier_NNN.py only gives the headings, the monthly amount from the prompt and snowball where the prompt asks for it. Every line it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every answer line exactly and in order, including "not possible", "never" and "n/a"
- Corner cases: 003 has minimums ($485) above the $450 a month, so "not possible"; 006 pays only the minimums while the Sallie Mae loan's interest ($348.33) exceeds its $300 minimum, so "never"; 005 has two cards at the same 24.99% APR (the smaller balance ranks first) and a 0% loan; 010 pays two cards off in month 1, listed in rank order (Macy's 30.49% before Target 28.15%); 004 has a totals row and a paid-off card to drop; 009 lists columns in another order with APR written without a percent sign

Feedback from human on verifiers:

## Updates from student PRs

### PR #92 (vedant-80, vjb5): vjb5: use cases 006-010 for three tasks, and two new tasks (debt-payoff-plan, tax-refund-estimate)
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: New task replacing the author's dropped etf-finder and houston-concerts: env/, skill/plan-debt-payoff/SKILL.md, use-cases/001-010.json each attaching the person's own debt CSV (headings vary; a totals row and paid-off debts are left out), verifiers/debts.py simulating the skill's month loop, avalanche by default or snowball when asked, and verifier_001-010.py naming each CSV's column headings and the monthly amount from the prompt. Author's pilot: codex 10/10
- Review points it touches: New task with no staff review yet; every field above is empty
- Your update:

### PR #93 (vedant-80, vjb5): vjb5: dsh-pyrun harness (run_python tool), gpt-oss-120b model, and final report
- Merged: yes (it adds harnesses/dsh-pyrun, a dsh variant with an MCP run_python tool, the model openai/gpt-oss-120b on DeepInfra in benchmark/run.py and benchmark/config.yaml, and reports/vjb5/). Checks on the merged result: uv run ruff check . passes; this task passes check with the case list widened to 001-010, and plain check fails only on the expected 001-005 line
- What changed: no task change beyond PR #92: it carries #92's task commits, identical to what #92 merged
- Review points it touches: none beyond PR #92's
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 differ in substance, each with its own CSV of real-looking lenders, rates and minimums and differently worded headings: avalanche with three debts (001), snowball (002, 008 with a 0% medical bill), not possible (003), totals row and paid-off card (004), equal APRs and a 0% family loan (005), never (006), one debt only (007), columns reordered and APR without % (009), two debts paid in the same month (010). 007 is the weakest: a single car loan paid above its minimum has no ranking or roll-over, so it is the same job as mortgage-payoff (same author) on a smaller loan. Expected answers (computed by verifiers/debts.py): 001 22 months $1,602.19; 002 37 $2,398.52; 003 not possible; 004 23 $2,702.60; 005 18 $872.24; 006 never; 007 35 $2,508.13; 008 29 $4,415.77; 009 37 $4,092.53; 010 9 $236.13. `./run.sh check task=debt-payoff-plan` fails only on the expected 001-005 line (007 replaced on 2026-12-16: a snowball over a student card and four federal loans, two of them $5,500.00, so the skill's tie-break, the higher APR first, decides the order and the interest: 46 months, $2,293.94)
- New problems: none in the task. Overlap to weigh: mortgage-payoff already covers one loan paid month by month with rounded interest and a "never" limit; this task adds several debts, ranking, minimums and roll-over, so it is not a duplicate, but 007 alone could be dropped or replaced with a multi-debt case
- **Suggested decision: done** — move from new to done: natural prompts over the person's own files, a general skill stating every rule the verifier checks, and a code verifier that recomputes each answer from the case's CSV; 007 is the only case that adds little
