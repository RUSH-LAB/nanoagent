# [ ] pt-portfolio-metrics

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, portfolio performance

Difficulty: Easy
  - Reason: Standard formulas on the person's own value history; the traps are the usual conventions (the sample standard deviation, 252 trading days, 52 weeks or 12 months a year by the spacing, the simple average return in the Sharpe ratio) and the edge cases: a fund that never moves has no Sharpe ratio, two values give no volatility, and a $0.00 value makes the history invalid

Skill summary: An investor downloads their account's value history from their broker (or keeps month-end values from statements) and asks how it has done; it works out the four standard measures: the total gain or loss, how much the value swings in a year (volatility), the return earned for that risk above a safe rate (the Sharpe ratio) and the worst fall from a high point (max drawdown); for example, an account that went from $47,599.95 over about three months lost 3.52% in total, with 12.95% volatility, a Sharpe ratio of -1.27 and a worst fall of 7.76%

Background (non-technical general description): Investors, advisers and fund analysts summarize how a portfolio or fund performed with standard measures: total return, volatility (how much the value swings), the Sharpe ratio (return earned per unit of risk, above a risk-free rate such as a government bill) and maximum drawdown (the worst peak-to-trough fall). They get the underlying values from broker or fund exports

## [ ] Task prompt

- Example: I downloaded my account history from my broker, it's attached. Can you work out how my portfolio has done over this stretch? Cumulative return, annualized volatility, Sharpe ratio and max drawdown. Use 2% for the risk-free rate.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with an account or fund history can use it, and it can work together with other skills such as reporting or comparison
- Unique and specific to the task prompt: No
  - Reason: It works for any value series and risk-free rate
- Reasonable: Yes
  - Reason: People really want these four numbers for their account or fund
- Why this specific skill: It fixes the conventions: sample standard deviation, arithmetic mean for Sharpe, periods per year, and refusing a bad series
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the four metrics the prompts ask for, the expected values are computed by rules.py from each case's series, and the 4-decimal fraction, n/a and invalid forms are in the skill's Output format
- Too vague, what it would miss: Not too vague for the metrics, but it accepts any value within half a unit of the 4th decimal of the exact one, so a value that rounds differently in the last digit can pass
- Corner cases: The flat fund of case 002 gives volatility 0.0000 and a Sharpe of n/a, and the two-value account of case 003 gives n/a for both, and the series with a $0.00 value in case 004 must answer invalid; all agree with the skill. A percentage such as 5.23 instead of 0.0523 is rejected; n/a and invalid are matched without case

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #89 (gitaher, x1): Add cases 006–010 for ten PersonalTrader tasks
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json and their files/006-010/ inputs added, and verifiers/verifier_006-010.py, each computing EXPECTED with the task's existing solver from the case's own file; skill, solver and cases 001-005 unchanged. Each case attaches balances.csv: 006 Friday balances at 3.75% risk-free, 007 a monthly statement with a correction in the middle, 008 the first trading week of June 2025, 009 a monthly series ending where it started at 4.25%, 010 weekly NAVs across a fund migration at 2%
- Review points it touches: Verifier, Corner cases: 007 and 010 ask whether the file is usable first (the invalid path the review lists for case 004); 009 is a flat-return year. The half-unit tolerance on the 4th decimal is unchanged. Task prompt: five more prompts
- Your update:

### PR #101 (lijiahuang1998, lh111): codex-lean: Codex with batching instructions, compared with Codex on the PersonalTrader tasks (lh111, x1)
- Merged: no: `uv run ruff check .` fails on the merged result: "F541 f-string without any placeholders --> reports/lh111/make_numbers.py:233:9 ... Found 1 error", so the merge was undone. The PR also adds harnesses/codex-lean (codex plus six system-prompt lines on batching reads and scripts), the model anthropic/claude-haiku-5.5 (provider claude-on-aws) in benchmark/run.py and benchmark/config.yaml, and reports/lh111/
- What changed: no task change beyond PR #89: it carries #89's cases 006-010 for this task, identical to what #89 merged
- Review points it touches: none beyond PR #89's; its report notes every harness fails pt-constraint-check case 002, whose verifier uses different tickers from its prompt
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: only cases 006-010 and their verifiers were added (PR #89); skill, rules.py, metrics.py and 001-005 are unchanged (`git diff 5e473e8e4 HEAD` shows 15 added files only) |
| Task prompt | Natural: "I downloaded my account history from my broker ... Use 2% for the risk-free rate." | Natural: 006 "Can you run the standard performance numbers on my Friday balances? We used 3.75% for the risk-free rate in this review." Short, conversational; 006 doesn't name the four metrics, the skill does |
| Skills | States the conventions: sample std, arithmetic mean in Sharpe, 252/52/12 by spacing, invalid series | Unchanged (SKILL.md:13-24); it covers every rule the new cases need: weekly → 52 (006, 010), out-of-order date → invalid (007), no rate → 0 (007, 008) |
| Verifier | Code-computed by rules.py from each case's series; 4-decimal tolerance of half a unit | Same: each verifier_006-010.py calls `solve(read_csv(case, "balances.csv", "Value"), rate, periods)`; rate and periods match the prompts and file spacing. No rule beyond the skill; half-unit tolerance unchanged (metrics.py:16) |
| Use cases | 001-005 | 001-010. 006 weekly $-formatted values at 3.75%; 007 monthly file with 2025-04-30 before 2025-03-31 → invalid; 008 five daily closes with a flat day, no rate (Sharpe 13.90); 009 monthly year that ends where it started yet has a positive arithmetic mean (Sharpe -0.1552 at 4.25%); 010 weekly NAVs with a 0 → invalid. Weak: 010 repeats 004's $0 trap; 007 and 010 prompts ("Is it usable?", "if the data holds up") point at the invalid answer |
| Difficulty | Easy | Easy; 009 (zero cumulative return, non-zero Sharpe) and 007 (out-of-order date, not covered by 001-005) add a little |

- Open points from the staff review: the half-unit tolerance on the 4th decimal (metrics.py:16) is still open, unchanged by the PRs; no other issue was raised.
- New problems: 010 is the same trap as 004 (a zero value → invalid; files/010/balances.csv:4 vs files/004/account_history.csv:3), so it adds no new substance; 007's prompt calls the out-of-order row "a correction" and both 007 and 010 ask whether the file is usable, which hints the answer. Real-looking but invented data in 006-010 (round values in 007-010). `./run.sh check task=pt-portfolio-metrics` fails only on the expected 001-005 file-count line.
- **Suggested decision: done** — the new cases are verified by the same code from their own files and follow the unchanged skill; 010 is a near-repeat of 004 and could be swapped for a different trap, but that does not block.
